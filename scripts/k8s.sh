#!/usr/bin/env bash
#
# Run the testoria-tests suite inside a Kubernetes Pod.
#
#   ./scripts/k8s.sh up        # create the local kind cluster (local only)
#   ./scripts/k8s.sh build     # build the image
#   ./scripts/k8s.sh load      # side-load into kind, or push to a registry
#   ./scripts/k8s.sh deploy    # namespace + Secret (from .env) + PVC
#   ./scripts/k8s.sh api       # run the API layer as a Job, stream logs, exit with its result
#   ./scripts/k8s.sh ui        # run the UI layer as a Job (Chromium headless in-Pod)
#   ./scripts/k8s.sh all       # build + load + deploy + api + ui
#   ./scripts/k8s.sh reports   # copy reports/ off the PVC to ./reports-k8s/
#   ./scripts/k8s.sh status    # jobs, pods, pvc
#   ./scripts/k8s.sh down      # delete the kind cluster (local) or the namespace (remote)
#
# Local (kind) is the default. To target a real cluster later — k3s/EKS on EC2 —
# set the context, an image your cluster can actually pull, and opt in explicitly:
#
#   K8S_CONTEXT=my-eks ALLOW_REMOTE=1 IMAGE=123456789012.dkr.ecr.eu-west-1.amazonaws.com/testoria-tests:0.1.0 \
#     ./scripts/k8s.sh build load deploy api
#
# The ALLOW_REMOTE gate exists because a stray apply against a shared cluster is
# expensive to undo. Nothing here touches a non-kind context without it.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

# Non-secret settings (resources, image, namespace) come from k8s/config.env.
# A real environment variable always wins, so a one-off override needs no edit:
#   MEM_LIMIT=8Gi CPU_LIMIT=4 ./scripts/k8s.sh ui
CONFIG_FILE="${CONFIG_FILE:-k8s/config.env}"
if [[ -f "$CONFIG_FILE" ]]; then
  while IFS='=' read -r key value; do
    [[ "$key" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || continue
    [[ -n "${!key-}" ]] && continue        # already set in the environment → keep it
    value="${value%%#*}"                   # strip trailing comment
    value="${value%"${value##*[![:space:]]}"}"
    printf -v "$key" '%s' "$value"
  done < <(grep -vE '^[[:space:]]*(#|$)' "$CONFIG_FILE")
fi

KIND_CLUSTER="${KIND_CLUSTER:-testoria}"
K8S_CONTEXT="${K8S_CONTEXT:-kind-${KIND_CLUSTER}}"
NS="${NS:-testoria-tests}"
IMAGE="${IMAGE:-testoria-tests:0.1.0}"
ENV_FILE="${ENV_FILE:-.env}"
ALLOW_REMOTE="${ALLOW_REMOTE:-0}"

CPU_REQUEST="${CPU_REQUEST:-500m}"
CPU_LIMIT="${CPU_LIMIT:-2}"
MEM_REQUEST="${MEM_REQUEST:-1Gi}"
MEM_LIMIT="${MEM_LIMIT:-4Gi}"
SHM_SIZE="${SHM_SIZE:-1Gi}"
UI_WAIT_TIMEOUT_MS="${UI_WAIT_TIMEOUT_MS:-60000}"

KUBECTL=(kubectl --context "$K8S_CONTEXT" -n "$NS")

log()  { printf '\033[1;36m[k8s]\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[k8s]\033[0m %s\n' "$*" >&2; }
die()  { printf '\033[1;31m[k8s]\033[0m %s\n' "$*" >&2; exit 1; }

# ---------------------------------------------------------------------------
# Safety: never act on a cluster we were not explicitly pointed at.
# ---------------------------------------------------------------------------
guard_context() {
  if [[ "$K8S_CONTEXT" != kind-* && "$ALLOW_REMOTE" != "1" ]]; then
    die "refusing to act on non-kind context '$K8S_CONTEXT'.
     This machine's default context is a shared remote cluster. If you really mean
     to target '$K8S_CONTEXT', re-run with ALLOW_REMOTE=1."
  fi
  kubectl config get-contexts -o name | grep -qx "$K8S_CONTEXT" \
    || die "context '$K8S_CONTEXT' does not exist. Run './scripts/k8s.sh up' first."
}

is_kind() { [[ "$K8S_CONTEXT" == kind-* ]]; }

# ---------------------------------------------------------------------------
cmd_up() {
  is_kind || die "'up' creates a kind cluster; context '$K8S_CONTEXT' is not a kind context."
  command -v kind >/dev/null || die "kind is not installed. See docs/03-engineering/kubernetes.md."
  if kind get clusters 2>/dev/null | grep -qx "$KIND_CLUSTER"; then
    log "kind cluster '$KIND_CLUSTER' already exists"
  else
    mkdir -p reports-k8s
    log "creating kind cluster '$KIND_CLUSTER'"
    kind create cluster --config k8s/kind-cluster.yaml
  fi
  kubectl --context "$K8S_CONTEXT" wait --for=condition=Ready node --all --timeout=180s
  log "cluster ready"
}

cmd_build() {
  log "building $IMAGE"
  docker build -t "$IMAGE" .
  log "smoke-testing the image (collect-only, no network calls to the SUT)"
  docker run --rm --entrypoint pytest "$IMAGE" --collect-only -q 2>&1 | tail -3
}

cmd_load() {
  guard_context
  if is_kind; then
    log "side-loading $IMAGE into kind cluster '$KIND_CLUSTER'"
    kind load docker-image "$IMAGE" --name "$KIND_CLUSTER"
  else
    # A bare name:tag has no registry host and cannot be pushed anywhere useful.
    [[ "$IMAGE" == *"/"* ]] || die "IMAGE='$IMAGE' has no registry host; a remote cluster cannot pull it."
    log "pushing $IMAGE"
    docker push "$IMAGE"
  fi
}

cmd_deploy() {
  guard_context
  [[ -f "$ENV_FILE" ]] || die "$ENV_FILE not found — it is the source of the Secret."

  kubectl --context "$K8S_CONTEXT" create namespace "$NS" \
    --dry-run=client -o yaml | kubectl --context "$K8S_CONTEXT" apply -f - >/dev/null
  log "namespace '$NS' ready"

  # Recreated every deploy so a rotated credential actually takes effect.
  # --from-env-file keeps this out of shell history and off the command line.
  "${KUBECTL[@]}" delete secret testoria-credentials --ignore-not-found >/dev/null
  "${KUBECTL[@]}" create secret generic testoria-credentials --from-env-file="$ENV_FILE" >/dev/null
  local keys
  keys="$("${KUBECTL[@]}" get secret testoria-credentials -o jsonpath='{.data}' | tr ',' '\n' | grep -c . || true)"
  log "secret 'testoria-credentials' created from $ENV_FILE (${keys} keys)"

  "${KUBECTL[@]}" apply -f k8s/pvc.yaml >/dev/null
  log "pvc 'testoria-reports' applied (Bound on first consumer)"
}

# Apply a Job with the image substituted, stream its logs, exit with its result.
run_job() {
  local layer="$1" manifest="k8s/job-$1.yaml" job="testoria-$1-tests"
  guard_context

  "${KUBECTL[@]}" delete job "$job" --ignore-not-found --wait=true >/dev/null
  log "starting job/$job — image=$IMAGE cpu=$CPU_REQUEST/$CPU_LIMIT mem=$MEM_REQUEST/$MEM_LIMIT shm=$SHM_SIZE"
  sed -e "s|image: testoria-tests:0.1.0|image: $IMAGE|" \
      -e "s|requests: *{ *cpu: *\"[^\"]*\", *memory: *\"[^\"]*\" *}|requests: { cpu: \"$CPU_REQUEST\", memory: \"$MEM_REQUEST\" }|" \
      -e "s|limits: *{ *cpu: *\"[^\"]*\", *memory: *\"[^\"]*\" *}|limits: { cpu: \"$CPU_LIMIT\", memory: \"$MEM_LIMIT\" }|" \
      -e "s|sizeLimit: .*|sizeLimit: $SHM_SIZE|" \
      -e "s|value: \"60000\"|value: \"$UI_WAIT_TIMEOUT_MS\"|" \
      -e "s|value: \"\"|value: \"${BROWSER_ARGS:-}\"|" \
      "$manifest" | "${KUBECTL[@]}" apply -f - >/dev/null

  log "waiting for a pod..."
  local pod=""
  for _ in $(seq 1 60); do
    pod="$("${KUBECTL[@]}" get pods -l "job-name=$job" -o name 2>/dev/null | head -1)"
    [[ -n "$pod" ]] && break
    sleep 2
  done
  [[ -n "$pod" ]] || die "no pod was created for job/$job — check 'kubectl -n $NS describe job/$job'"

  # Wait for the container to start before tailing, otherwise logs -f races the pull.
  "${KUBECTL[@]}" wait --for=jsonpath='{.status.phase}'=Running "$pod" --timeout=300s >/dev/null 2>&1 || true
  "${KUBECTL[@]}" logs -f "$pod" 2>/dev/null || true

  # The stream ending is not the verdict — read the Job's own status.
  for _ in $(seq 1 30); do
    local succeeded failed
    succeeded="$("${KUBECTL[@]}" get job "$job" -o jsonpath='{.status.succeeded}' 2>/dev/null || true)"
    failed="$("${KUBECTL[@]}" get job "$job" -o jsonpath='{.status.failed}' 2>/dev/null || true)"
    if [[ "${succeeded:-0}" -ge 1 ]]; then log "job/$job SUCCEEDED"; return 0; fi
    if [[ "${failed:-0}" -ge 1 ]]; then
      warn "job/$job FAILED"
      "${KUBECTL[@]}" describe "$pod" | sed -n '/^Events:/,$p' | head -20
      return 1
    fi
    sleep 2
  done
  die "job/$job did not reach a terminal state"
}

cmd_reports() {
  guard_context
  local helper=testoria-reports-helper
  "${KUBECTL[@]}" delete pod "$helper" --ignore-not-found --wait=true >/dev/null
  # Any image with a shell works; busybox keeps the pull tiny.
  "${KUBECTL[@]}" run "$helper" --image=busybox:1.36 --restart=Never \
    --overrides='{"spec":{"containers":[{"name":"'"$helper"'","image":"busybox:1.36","command":["sleep","300"],"volumeMounts":[{"name":"reports","mountPath":"/reports"}]}],"volumes":[{"name":"reports","persistentVolumeClaim":{"claimName":"testoria-reports"}}]}}' >/dev/null
  "${KUBECTL[@]}" wait --for=condition=Ready pod/"$helper" --timeout=120s >/dev/null
  mkdir -p reports-k8s
  "${KUBECTL[@]}" cp "$helper:/reports" ./reports-k8s >/dev/null 2>&1 || true
  "${KUBECTL[@]}" delete pod "$helper" --ignore-not-found --wait=false >/dev/null
  log "reports copied to ./reports-k8s"
  find reports-k8s -type f | head -20
}

cmd_status() {
  guard_context
  "${KUBECTL[@]}" get jobs,pods,pvc
}

cmd_down() {
  if is_kind; then
    log "deleting kind cluster '$KIND_CLUSTER'"
    kind delete cluster --name "$KIND_CLUSTER"
  else
    guard_context
    log "deleting namespace '$NS' on '$K8S_CONTEXT'"
    kubectl --context "$K8S_CONTEXT" delete namespace "$NS" --ignore-not-found
  fi
}

main() {
  [[ $# -gt 0 ]] || { sed -n '3,28p' "$0" | sed 's/^# \{0,1\}//'; exit 1; }
  for arg in "$@"; do
    case "$arg" in
      up)      cmd_up ;;
      build)   cmd_build ;;
      load)    cmd_load ;;
      deploy)  cmd_deploy ;;
      api)     run_job api ;;
      ui)      run_job ui ;;
      all)     cmd_build; cmd_load; cmd_deploy; run_job api; run_job ui ;;
      reports) cmd_reports ;;
      status)  cmd_status ;;
      down)    cmd_down ;;
      *)       die "unknown command '$arg'" ;;
    esac
  done
}

main "$@"

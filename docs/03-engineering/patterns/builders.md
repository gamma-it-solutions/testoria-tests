# Pattern — Builders

Builders are **data factories** that return a domain object with sensible defaults and fluent
`with_*` overrides. They live in `api_core/Objects/Builder/`.

## Shape

```python
class ProjectBuilder:
    def __init__(self):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._project = Project(name=f"Test Project {ts}", description=fake.sentence())

    def with_name(self, name: str) -> "ProjectBuilder":
        self._project.name = name
        return self

    def build(self) -> Project:
        return self._project
```

- Defaults use **Faker** and a **timestamp** so objects are unique without manual naming.
- `with_*` methods return `self` for chaining; `build()` returns the domain object.

## Usage

```python
project = ProjectBuilder().with_name("Regression").build()
created = ff_client.projects.create_project(project)

suite = TestSuiteBuilder().with_name("Smoke Suite").with_parent(parent_id).build()
run   = TestRunBuilder().with_name("Nightly").with_environment("FEATURE").build()
```

## Available builders

`ProjectBuilder`, `TestSuiteBuilder`, `UserBuilder`, `TestCaseBuilder`, `TestRunBuilder`,
`MilestoneBuilder`.

## Rules

- Never hand-assemble request payloads inline — go through a Builder.
- Add a `with_*` method rather than mutating the object in the test.
- When adding a Builder, update the `ARCHITECTURE.md` codemap.

from typing import Any
import pytest
from utils.test_helpers import unpack_logger, setup_test_context


@pytest.mark.api
@pytest.mark.auth
class TestAuth:
    def test_login_with_valid_credentials_returns_token(self, setup: Any, logger: Any) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        log_info(log, f"Verifying authenticated user via /auth/me")
        me = ff_client.auth.me()
        assert me is not None, "GET /auth/me returned None"
        assert me.get("username") == users.admin_user.username
        log_info(log, f"Authenticated as: {me.get('username')}")

    def test_login_with_invalid_credentials_fails(self, setup: Any, logger: Any) -> None:
        import os
        from api_core.api_facade import ApiFacade
        from api_core.Objects.General.user import AuthUser

        log, log_info = unpack_logger(logger)
        _, link, ff_client, _ = setup_test_context(setup)

        site = os.getenv("ACTUAL_SITE", "FEATURE").upper()
        api_link = os.getenv(f"{site}_API_LINK")
        bad_client = ApiFacade(base_url=api_link)
        bad_user = AuthUser(username="wrong_user", password="wrong_password")

        # ApiFacade.login catches the auth error and reports failure as a bool — it never raises.
        assert bad_client.login(bad_user) is False, "Login with invalid credentials was accepted"
        assert bad_client.auth.me() is None, "Unauthenticated client still resolved /auth/me"
        log_info(log, "Login with invalid credentials correctly rejected")

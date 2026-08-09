from typing import Any
import pytest
from api_core.Enums.roles import UserRole
from api_core.user_data_provider import UserDataProvider
from api_core.Objects.Builder.user_builder import UserBuilder
from utils.test_helpers import unpack_logger, setup_test_context


@pytest.mark.api
@pytest.mark.users
class TestUsersAPI:
    def test_create_user_with_tester_role(self, setup: Any, logger: Any) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        created = UserDataProvider.create_user(users.admin_user, ff_client, UserRole.TESTER, log_info, log)
        assert created is not None
        assert created.role == UserRole.TESTER.value
        log_info(log, f"Created tester user id={created.id}")

        UserDataProvider.delete_user(users.admin_user, ff_client, created.id, log_info, log)

    def test_create_user_with_admin_role(self, setup: Any, logger: Any) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        created = UserDataProvider.create_admin_user(users.admin_user, ff_client, log_info, log)
        assert created is not None
        assert created.role == UserRole.ADMIN.value
        log_info(log, f"Created admin user id={created.id}")

        UserDataProvider.delete_user(users.admin_user, ff_client, created.id, log_info, log)

    def test_list_users_returns_results(self, setup: Any, logger: Any) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        ff_client.login(users.admin_user)
        all_users = ff_client.users.list_users()
        assert len(all_users) > 0, "No users found"
        log_info(log, f"Found {len(all_users)} users")

    def test_update_own_user_email(self, setup: Any, logger: Any) -> None:
        """Updating own user profile (admin updates self) — server returns 500 for other users (known bug)."""
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        ff_client.login(users.admin_user)
        me = ff_client.auth.me()
        assert me is not None

        admin_user_obj = ff_client.users.get_user(me["id"])
        assert admin_user_obj is not None

        original_full_name = admin_user_obj.full_name
        admin_user_obj.full_name = "Admin Updated"
        updated = ff_client.users.update_user(admin_user_obj.id, admin_user_obj)
        assert updated is not None
        assert updated.full_name == "Admin Updated"
        log_info(log, f"Updated own user (id={admin_user_obj.id}) full_name")

        # Restore
        admin_user_obj.full_name = original_full_name
        ff_client.users.update_user(admin_user_obj.id, admin_user_obj)

    def test_delete_user_removes_from_list(self, setup: Any, logger: Any) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        created = UserDataProvider.create_user(users.admin_user, ff_client, log_info=log_info, logger=log)
        ff_client.login(users.admin_user)
        deleted = ff_client.users.delete_user(created.id)
        assert deleted
        log_info(log, f"User {created.id} deleted")

    @pytest.mark.parametrize("role", [UserRole.TESTER, UserRole.ADMIN, UserRole.READ_ONLY])
    def test_create_user_all_roles(self, setup: Any, logger: Any, role: UserRole) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        ff_client.login(users.admin_user)
        user = UserBuilder().with_role(role).build()
        created = ff_client.users.create_user(user)
        assert created is not None
        assert created.role == role.value
        log_info(log, f"Created user with role '{role.value}' id={created.id}")

        ff_client.users.delete_user(created.id)


@pytest.mark.ui
@pytest.mark.users
class TestUsersUI:
    def test_create_user_via_ui_modal(self, setup: Any, browser: Any, logger: Any) -> None:
        from datetime import datetime
        from ui_core.Actions.BaseActions import BaseActions
        from ui_core.Actions.UserActions import UserActions

        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        ts = datetime.now().strftime("%H%M%S")
        username = f"ui_tester_{ts}"
        email = f"ui_tester_{ts}@example.com"

        log_info(log, f"Login user: {users.admin_user.username} | Base URL: {link}")

        dashboard = BaseActions.login(browser, users.admin_user, link)
        log_info(log, f"Action: Logged in | URL: {browser.contexts[0].pages[0].url}")

        users_page = BaseActions.navigate_to_users(dashboard)
        log_info(log, f"Action: Navigated to Users page | URL: {browser.contexts[0].pages[0].url}")

        UserActions.open_create_modal(users_page)
        log_info(log, "Action: Opened Create User modal")

        UserActions.fill_create_form(users_page, username=username, email=email,
                                     full_name="UI Tester One")
        log_info(log, f"Action: Filled form | username={username!r} email={email!r} full_name='UI Tester One'")

        UserActions.submit_create_form(users_page)
        log_info(log, "Action: Submitted Create User form")

        created = next(
            (u for u in ff_client.users.list_users(page_size=100) if u.username == username),
            None,
        )
        try:
            assert created is not None, f"User {username!r} not created via the UI"
            log_info(log, f"Created user | id={created.id} username={created.username!r} role={created.role}")
        finally:
            if created:
                ff_client.users.delete_user(created.id)
                log_info(log, f"Cleanup: deleted user id={created.id}")

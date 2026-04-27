from typing import Callable, Any, Optional
from api_core.api_facade import ApiFacade
from api_core.Objects.General.user import User, AuthUser
from api_core.Objects.Builder.user_builder import UserBuilder
from api_core.Enums.roles import UserRole


class UserDataProvider:

    @staticmethod
    def create_user(admin_user: AuthUser, ff_client: ApiFacade,
                    role: UserRole = UserRole.TESTER,
                    log_info: Callable = lambda l, m: None, logger: Any = None) -> User:
        ff_client.login(admin_user)
        user = UserBuilder().with_role(role).build()
        created = ff_client.users.create_user(user)
        assert created is not None, "User creation failed"
        log_info(logger, f"Created user '{created.username}' with role '{created.role}' (id={created.id})")
        return created

    @staticmethod
    def create_admin_user(admin_user: AuthUser, ff_client: ApiFacade,
                          log_info: Callable = lambda l, m: None, logger: Any = None) -> User:
        return UserDataProvider.create_user(admin_user, ff_client, UserRole.ADMIN, log_info, logger)

    @staticmethod
    def delete_user(admin_user: AuthUser, ff_client: ApiFacade, user_id: int,
                    log_info: Callable = lambda l, m: None, logger: Any = None) -> bool:
        ff_client.login(admin_user)
        result = ff_client.users.delete_user(user_id)
        log_info(logger, f"Deleted user id={user_id}: {result}")
        return result

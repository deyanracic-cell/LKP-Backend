from dependency_injector import containers, providers

from core.srv.db.repositories.users import UserMongoRepository
from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.security.containers import SecurityAppContainer
from core.srv.services.users.services.user import UserService


class UsersAppContainer(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(
        modules=[
            "core.api.apps.auth.routes",
            "core.admin_panel.admin",
            "core.admin_panel.start",
            "core.admin_panel.users_roles",
            "core.srv.security.dependencies",
            "core.srv.func.func",
            "core.srv.app_log",
            "core.api.apps.comm.routes",
        ]
    )
    # "core.srv.dependencies",

    _core = providers.Container(ServiceCoreContainer, app_name=providers.Object("Users"))

    _user_repository = providers.Singleton(UserMongoRepository)

    user_service = providers.Factory(
        UserService,
        app_logger=_core.app_logger,
        _security_service=SecurityAppContainer.security_service,
        _user_security_service=SecurityAppContainer.user_security_service,
        _user_repository=_user_repository,
    )

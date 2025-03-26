from dependency_injector import containers, providers

from core.srv.db.repositories.users import UserMongoRepository
from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.security.services.permissions.container.security import SecurityContainer
from core.srv.services.security.services.security import SecurityService
from core.srv.services.security.services.user_security import UserSecurityService


class SecurityAppContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения"""

    wiring_config = containers.WiringConfiguration(
        modules=(
            "core.api.apps.auth.routes",
            "core.admin_panel.start",
            "core.srv.security.dependencies",
            "core.srv.login_redirect",
            "core.srv.func.func",
        )
    )

    _core = providers.Container(ServiceCoreContainer, app_name=providers.Object("Security"))

    security_service = providers.Factory(
        SecurityService,
        app_logger=_core.app_logger,
    )

    user_security_service = providers.Factory(
        UserSecurityService,
        app_logger=_core.app_logger,
        _user_repository=providers.Singleton(UserMongoRepository),
        _security_service=security_service,
        _user_permissions_service=SecurityContainer.service,
    )

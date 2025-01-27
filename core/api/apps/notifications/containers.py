from dependency_injector import containers, providers

from core.api.apps.notifications.service_v1 import NotificationsService


class NotificationsContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Notifications"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    notifications_service = providers.Factory(NotificationsService)

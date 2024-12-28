from dependency_injector import containers
from dependency_injector.wiring import inject, providers, Provide

from core.srv.services.core.containers.core import ServiceCoreContainer

from core.api.apps.notifications.containers import NotificationsContainer
from core.api.apps.form_supplier.service_v1 import RemoveOldFormsService


class RemoveOldFormsAppContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения"""
    wiring_config = containers.WiringConfiguration(modules=[])

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("RemoveOldForms")
    )

    notify_container = providers.Container(NotificationsContainer)

    service = providers.Factory(
        RemoveOldFormsService,
        app_logger=_core.app_logger,
        notifications=notify_container.notifications_service
    )


@inject
async def remove_old_forms() -> None:
    await RemoveOldFormsAppContainer.service().remove_outdated_forms()

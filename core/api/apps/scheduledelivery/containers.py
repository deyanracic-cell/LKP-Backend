from dependency_injector import containers, providers
from core.api.apps.scheduledelivery.service_v1 import ScheduleService, ConditionService, ApplicationService, CommonService
from core.srv.services.client_1c.containers import Client1cContainer


class ScheduleDeliveryContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Scheduledelivery"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    _client1c_container = providers.Container(
        Client1cContainer
    )

    common_service = providers.Factory(
        CommonService,
        client1c_container=_client1c_container
    )

    schedule_service = providers.Factory(
        ScheduleService,
        client1c_container=_client1c_container
    )

    condition_service = providers.Factory(
        ConditionService,
        client1c_container=_client1c_container
    )

    application_service = providers.Factory(
        ApplicationService,
        client1c_container=_client1c_container
    )


from dependency_injector import containers
from dependency_injector.wiring import inject, providers, Provide

from core.srv.services.kafka.consumer import ConsumerConfiguration
from core.srv.services.kafka.containers import KafkaAppContainer
from core.srv.services.core.containers.core import ServiceCoreContainer

from core.api.apps.notifications.containers import NotificationsContainer
from core.api.apps.form_supplier.schemas.messages import FormStatusKafkaMessageData
from core.api.apps.form_supplier.service_v1 import UpdateFormStatusService

from core.srv.config import KAFKA_FORM_STATUS_TOPIC, KAFKA_URL, KAFKA_USER, KAFKA_PASSWORD


class UpdateFormStatusAppContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения"""
    wiring_config = containers.WiringConfiguration(modules=[])

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("UpdateFormStatus")
    )

    configuration = ConsumerConfiguration(
        bootstrap_servers=KAFKA_URL,
        user=KAFKA_USER,
        password=KAFKA_PASSWORD,
        group_id='lkp_group',
        topic=KAFKA_FORM_STATUS_TOPIC,
        run_duration_seconds=10 * 60
    )

    kafka_container = providers.Container(
        KafkaAppContainer,
        model=FormStatusKafkaMessageData,
        configuration=configuration
    )

    notify_container = providers.Container(NotificationsContainer)

    service = providers.Factory(
        UpdateFormStatusService,
        app_logger=_core.app_logger,
        kafka=kafka_container.service,
        notifications=notify_container.notifications_service
    )


@inject
async def update_form_status_from_kafka() -> None:
    await UpdateFormStatusAppContainer.service().update_status_from_kafka()

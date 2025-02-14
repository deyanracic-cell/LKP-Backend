from dependency_injector import containers
from dependency_injector.wiring import inject, providers

from core.api.apps.wares.schemas.messages import WaresGroupsKafkaMessageData
from core.api.apps.wares.service_v1 import LoadWaresGroupsService
from core.srv.config import KAFKA_PASSWORD, KAFKA_URL, KAFKA_USER, KAFKA_WARES_GROUPS_TOPIC
from core.srv.db.repositories.wares_group import WaresGroupMongoRepository
from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.kafka.consumer import ConsumerConfiguration
from core.srv.services.kafka.containers import KafkaAppContainer


class UploadWaresGroupsAppContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения"""

    wiring_config = containers.WiringConfiguration(modules=("core.srv.jobs.load_wares_groups_from_kafka",))

    _core = providers.Container(ServiceCoreContainer, app_name=providers.Object("LoadWaresGroups"))

    configuration = ConsumerConfiguration(
        bootstrap_servers=KAFKA_URL,
        user=KAFKA_USER,
        password=KAFKA_PASSWORD,
        group_id="lkp_group",
        topic=KAFKA_WARES_GROUPS_TOPIC,
        run_duration_seconds=10 * 60,
    )

    kafka_container = providers.Container(
        KafkaAppContainer, model=WaresGroupsKafkaMessageData, configuration=configuration
    )

    service = providers.Factory(
        LoadWaresGroupsService,
        app_logger=_core.app_logger,
        _kafka=kafka_container.service,
        _wares_group_repository=providers.Factory(WaresGroupMongoRepository),
    )


@inject
async def load_wares_groups_from_kafka() -> None:
    await UploadWaresGroupsAppContainer.service().load_wares_group_from_kafka()

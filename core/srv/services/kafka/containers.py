from dependency_injector import containers, providers
from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.kafka.services import KafkaService


class KafkaAppContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения работы с Кафкой"""

    # wiring_config = containers.WiringConfiguration(modules=[".routes"])

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("Kafka")
    )

    kafka_service = providers.Factory(
        KafkaService,
        app_logger=_core.app_logger,
    )

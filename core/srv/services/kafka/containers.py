from dependency_injector import containers, providers
from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.kafka.consumer import KafkaConsumerService
from core.srv.services.kafka.services import KafkaService


class ConsumerContainer(containers.DeclarativeContainer):
    """Контейнер приложения консюмера Кафки"""

    # wiring_config = containers.WiringConfiguration(modules=[".routes"])

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("Kafka")
    )

    service = providers.Factory(
        KafkaConsumerService,
        app_logger=_core.app_logger,
    )


class KafkaAppContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения работы с Кафкой"""

    # wiring_config = containers.WiringConfiguration(modules=[".routes"])

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("Kafka")
    )

    _consumer_container = providers.Container(
        ConsumerContainer
    )

    service = providers.Factory(
        KafkaService,
        app_logger=_core.app_logger,
        _consumer=_consumer_container.service
    )

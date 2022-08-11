from typing import TypeVar

from dependency_injector import containers, providers
from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.kafka.consumer import KafkaConsumerService
from core.srv.services.kafka.schemas.messages import KafkaMessageData
from core.srv.services.kafka.services import KafkaService
from core.srv.services.undersupply.services.transfer.schemas.messages import OrderHistoryKafkaMessageData


class ConsumerContainer(containers.DeclarativeContainer):
    """Контейнер приложения консюмера Кафки"""

    # wiring_config = containers.WiringConfiguration(modules=[".routes"])

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("Kafka")
    )

    model = providers.Dependency()
    configuration = providers.Dependency()

    service = providers.Factory(
        KafkaConsumerService,
        app_logger=_core.app_logger,
        _model=model,
        _configuration=configuration
    )


class KafkaAppContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения работы с Кафкой"""

    # wiring_config = containers.WiringConfiguration(modules=[".routes"])

    model = providers.Dependency()
    configuration = providers.Dependency()

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("Kafka")
    )

    _consumer_container = providers.Container(
        ConsumerContainer,
        model=model,
        configuration=configuration
    )

    service = providers.Factory(
        KafkaService,
        app_logger=_core.app_logger,
        _consumer=_consumer_container.service
    )

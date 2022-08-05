from dependency_injector import containers, providers
from core.srv.db.repositories.order_hystory import OrderHistoryMongoRepository
from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.kafka.containers import KafkaAppContainer, ConsumerContainer
from core.srv.services.undersupply.services.transfer.schemas.messages import OrderHistoryKafkaMessageData
from core.srv.services.undersupply.services.transfer.services import OrderHistoryTransferService


class OrderHistoryTransferAppContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения"""

    # wiring_config = containers.WiringConfiguration(modules=[".routes"])

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("OrderHistoryTransfer")
    )

    # _consumer_container = providers.Container(
    #     ConsumerContainer,
    #     model=OrderHistoryKafkaMessageData
    # )

    _kafka_container = providers.Container(
        KafkaAppContainer,
        # _consumer_container=_consumer_container,
        model=OrderHistoryKafkaMessageData
    )

    transfer_service = providers.Factory(
        OrderHistoryTransferService,
        app_logger=_core.app_logger,
        _kafka=_kafka_container.service,
        _order_history_repository=providers.Factory(OrderHistoryMongoRepository),
    )

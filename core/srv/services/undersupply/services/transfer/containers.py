from dependency_injector import containers, providers
from core.srv.db.repositories.order_hystory import OrderHistoryMongoRepository
from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.undersupply.services.transfer.services import OrderHistoryTransferService


class OrderHistoryTransferAppContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения"""

    # Позже опишу, к каким модулям привязывать
    # wiring_config = containers.WiringConfiguration(modules=(
    #     "core.srv.func.func",
    # ))

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("OrderHistoryTransfer")
    )

    transfer_service = providers.Factory(
        OrderHistoryTransferService,
        app_logger=_core.app_logger,
        _order_history_repository=providers.Factory(OrderHistoryMongoRepository),
    )

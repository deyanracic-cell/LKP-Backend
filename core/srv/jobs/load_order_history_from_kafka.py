from dependency_injector.wiring import inject, Provide
from core.srv.services.undersupply.services.transfer.containers import OrderHistoryTransferAppContainer
from core.srv.services.undersupply.services.transfer.services import AbstractOrderHistoryTransfer


@inject
async def load_order_history_from_kafka(
        order_history_transfer: AbstractOrderHistoryTransfer = Provide[OrderHistoryTransferAppContainer.transfer_service]
) -> None:
    """
    Загрузка истории заказов из Кафки
    """

    # загрузка товаров из процессинга
    await order_history_transfer.import_order_history_in_db()

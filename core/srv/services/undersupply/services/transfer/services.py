import dataclasses
from typing import ClassVar, Optional, List, Set

from bson import Decimal128
from loguru import logger
from odmantic import ObjectId

from core.base.models import Offer, PromoProductProcessing, Product, Store
from core.base.schemas.loymax.systemapi.v1.loymax import MerchantDto, OfferDto
from core.srv.api.processing_new.apps.goods_groups.services import GoodsGroupsProcessingService, \
    GoodsCodesProcessingService
from core.srv.api.processing_new.apps.offers.services.offers_export import OffersExportService
from core.srv.api.processing_new.exceptions import ProcessingException
from core.srv.api.processing_new.logger import pipeline_logger
from core.srv.api.processing_new.services import BaseProcessingService
from core.srv.db.mongodb import engine
from core.srv.services.offers.services.transfer.offer_actions.processing import OfferActionProcessing
from core.srv.services.offers.services.transfer.offer_filters.processing import OfferFilterProcessing, \
    OfferFilterHandlerNotFoundException
from core.srv.services.products.exceptions import ProductsPriceException
from core.srv.services.products.services.products import ProductService
from core.srv.services.products.services.promo_products import PromoProductService
from core.srv.utils.money.money import Money

from core.srv.db.repositories.order_hystory import OrderHistoryMongoRepository


@dataclasses.dataclass
class OrderHistoryTransferService(BaseProcessingService):
    """
    Сервис для импорта истории заказов из Kafka
    """

    _order_history_repository: OrderHistoryMongoRepository

    @logger.catch(exclude=ProcessingException, reraise=True, onerror=pipeline_logger.service.onerror)
    async def import_offers_in_db(self):
        """
        Импортировать акции из процессинга в БД Лояльности
        """
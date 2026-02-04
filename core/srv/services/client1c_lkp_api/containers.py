"""Контейнеры для API-клиентов 1C."""

from dependency_injector import containers, providers

from core.srv.config import LKP_1C_URL, LKP_AUTHORIZATION
from core.srv.func.http_client import AsyncBaseApi
from core.srv.messages_log import MessagesLog
from core.srv.services.client1c_lkp_api.core import (
    CitiesApiClient,
    SegmentsApiClient,
    StoresApiClient,
    SupplierApiClient,
    UserApiClient,
    WaresGroupsApiClient,
)
from core.srv.services.client1c_lkp_api.invoices import Client1cInvoicesService
from core.srv.services.client1c_lkp_api.outsourcing import Client1cOutsourcingService
from core.srv.services.client1c_lkp_api.promo import Client1cPromoService


class Client1cApiClientsContainer(containers.DeclarativeContainer):
    """Контейнер для API-клиентов работы с сущностями 1C."""

    # HTTP-клиент
    _http_client = providers.Factory(AsyncBaseApi)
    _logger = providers.Factory(MessagesLog)

    # Общие параметры для всех клиентов
    _authorization = f"Basic {LKP_AUTHORIZATION}"
    _base_url = LKP_1C_URL

    # API-клиенты для разных сущностей
    cities = providers.Singleton(
        CitiesApiClient,
        authorization=_authorization,
        api_client=_http_client,
        logger_instance=_logger,
        base_url=_base_url,
    )

    user = providers.Singleton(
        UserApiClient,
        authorization=_authorization,
        api_client=_http_client,
        logger_instance=_logger,
        base_url=_base_url,
    )

    supplier = providers.Singleton(
        SupplierApiClient,
        authorization=_authorization,
        api_client=_http_client,
        logger_instance=_logger,
        base_url=_base_url,
    )

    segments = providers.Singleton(
        SegmentsApiClient,
        authorization=_authorization,
        api_client=_http_client,
        logger_instance=_logger,
        base_url=_base_url,
    )

    stores = providers.Singleton(
        StoresApiClient,
        authorization=_authorization,
        api_client=_http_client,
        logger_instance=_logger,
        base_url=_base_url,
    )

    wares_groups = providers.Singleton(
        WaresGroupsApiClient,
        authorization=_authorization,
        api_client=_http_client,
        logger_instance=_logger,
        base_url=_base_url,
    )

    # Специализированные сервисы для разделов API
    invoices = providers.Singleton(
        Client1cInvoicesService,
        authorization=_authorization,
        api_client=_http_client,
        logger_instance=_logger,
        base_url=_base_url,
    )

    outsourcing = providers.Singleton(
        Client1cOutsourcingService,
        authorization=_authorization,
        api_client=_http_client,
        logger_instance=_logger,
        base_url=_base_url,
    )

    promo = providers.Singleton(
        Client1cPromoService,
        authorization=_authorization,
        api_client=_http_client,
        logger_instance=_logger,
        base_url=_base_url,
    )

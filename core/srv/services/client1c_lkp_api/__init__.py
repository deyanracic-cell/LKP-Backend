"""API-клиенты для работы с сущностями 1C API."""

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

__all__ = [
    "CitiesApiClient",
    "SegmentsApiClient",
    "StoresApiClient",
    "SupplierApiClient",
    "UserApiClient",
    "WaresGroupsApiClient",
    "Client1cInvoicesService",
    "Client1cOutsourcingService",
    "Client1cPromoService",
]

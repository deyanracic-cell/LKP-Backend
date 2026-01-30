from dependency_injector import containers, providers

from core.api.apps.invoices.service_v1 import InvoiceService, RegisterService
from core.srv.config import LKP_1C_URL, LKP_AUTHORIZATION
from core.srv.func.http_client import AsyncBaseApi
from core.srv.messages_log import MessagesLog
from core.srv.services.client1c_lkp_api import Client1cInvoicesService


class Client1cInvoicesContainer(containers.DeclarativeContainer):
    """Контейнер для Client1cInvoicesService"""

    _http_client = providers.Factory(AsyncBaseApi)
    _logger_instance = providers.Factory(MessagesLog)

    service = providers.Singleton(
        Client1cInvoicesService,
        authorization=f"Basic {LKP_AUTHORIZATION}",
        api_client=_http_client,
        logger_instance=_logger_instance,
        base_url=LKP_1C_URL,
    )


class InvoiceContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Invoices"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    _client1c_invoices_container = providers.Container(Client1cInvoicesContainer)

    invoice_service = providers.Factory(InvoiceService, client1c_container=_client1c_invoices_container)

    register_service = providers.Factory(RegisterService, client1c_container=_client1c_invoices_container)

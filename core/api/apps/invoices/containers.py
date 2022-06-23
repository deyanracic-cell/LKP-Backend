from dependency_injector import containers, providers
from core.api.apps.invoices.service_v1 import InvoiceService, RegisterService
from core.srv.services.client_1c.containers import Client1cContainer


class InvoiceContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Invoices"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    _client1c_container = providers.Container(
        Client1cContainer
    )

    invoice_service = providers.Factory(
        InvoiceService,
        client1c_container=_client1c_container
    )

    register_service = providers.Factory(
        RegisterService,
        client1c_container=_client1c_container
    )


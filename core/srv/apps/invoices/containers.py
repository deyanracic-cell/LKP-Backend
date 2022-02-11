from dependency_injector import containers, providers
from core.srv.apps.invoices.service_v1 import InvoiceService, RegisterService


class InvoiceContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Invoices"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    invoice_service = providers.Factory(
        InvoiceService
    )

    register_service = providers.Factory(
        RegisterService
    )

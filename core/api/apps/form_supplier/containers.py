from dependency_injector import containers, providers

from core.api.apps.form_supplier.service_v1 import FormSupplierService
from core.srv.config import LKP_AUTHORIZATION, LKP_CORPORTAL_AUTHORIZATION
from core.srv.func.http_client import AsyncBaseApi
from core.srv.messages_log import MessagesLog
from core.srv.services.client_1c.containers import Client1cContainer
from core.srv.services.client_1c.services.client_1c import Client1cService
from core.srv.services.core.containers.core import ServiceCoreContainer


class FormSupplierContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения FormSupplier"""

    wiring_config = containers.WiringConfiguration(modules=[
        ".routes",
        # "core.srv.security.dependencies",
        # "core.srv.login_redirect",
        # "core.srv.func.func",
    ])

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("Security")
    )

    _client1c_container = providers.Container(
        Client1cContainer
    )

    _client1C = providers.Factory(
        Client1cService,
        authorization=f'Basic {LKP_AUTHORIZATION}',
        api_client=AsyncBaseApi(),
        logger=MessagesLog()
    )

    _client_corportal = providers.Factory(
        Client1cService,
        authorization=f'Basic {LKP_CORPORTAL_AUTHORIZATION}',
        api_client=AsyncBaseApi(),
        logger=MessagesLog()
    )

    form_supplier_service = providers.Factory(
        FormSupplierService,
        client1c_container=_client1c_container,
        client_corportal_container=_client_corportal
    )

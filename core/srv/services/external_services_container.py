"""Контейнер для внешних сервисов с dependency injection."""

from dependency_injector import containers, providers

from core.srv.config import LKP_1C_URL, LKP_AUTHORIZATION, LKP_CORPORTAL_AUTHORIZATION, SMS_LOGIN, SMS_PASSWORD, SMS_URL
from core.srv.func.http_client import AsyncBaseApi
from core.srv.messages_log import MessagesLog
from core.srv.services.client1c_service import Client1cBusinessService
from core.srv.services.corportal_service import CorPortalService
from core.srv.services.dadata_service import DaDataService
from core.srv.services.diadoc_service import DiadocService
from core.srv.services.http_client_adapter import HttpClientAdapter
from core.srv.services.idoc_service import IdocService
from core.srv.services.sms_service import SmsService


class ExternalServicesContainer(containers.DeclarativeContainer):
    """Контейнер для внешних сервисов с dependency injection."""

    wiring_config = containers.WiringConfiguration(
        modules=(
            "core.admin_panel.users_roles",
            "core.api.apps.registration.routes",
            "core.api.apps.form_supplier.routes",
        ),
        auto_wire=False,
    )

    # HTTP-клиенты для адаптеров
    _corportal_async_client = providers.Factory(
        AsyncBaseApi, headers={"Authorization": f"Basic {LKP_CORPORTAL_AUTHORIZATION}"}
    )
    _general_async_client = providers.Factory(AsyncBaseApi)

    # HTTP-клиенты со специфичными конфигурациями
    corportal_http_client = providers.Factory(HttpClientAdapter, http_client=_corportal_async_client)

    # DaData HTTP-клиент больше не нужен - используем библиотеку напрямую

    # Общий HTTP-клиент для других сервисов
    general_http_client = providers.Factory(HttpClientAdapter, http_client=_general_async_client)

    # HTTP-клиент для 1C сервиса
    _1c_http_client = providers.Factory(AsyncBaseApi)

    # Logger instance provider
    _logger_instance = providers.Factory(MessagesLog)

    # Внешние сервисы
    corportal_service = providers.Factory(CorPortalService, http_client=corportal_http_client)

    # 1C сервис с высокоуровневыми бизнес-методами
    client1c_service = providers.Factory(
        Client1cBusinessService,
        authorization=f"Basic {LKP_AUTHORIZATION}",
        api_client=_1c_http_client,
        logger_instance=_logger_instance,
        base_url=LKP_1C_URL,
    )

    dadata_service = providers.Factory(DaDataService)

    idoc_service = providers.Factory(IdocService, http_client=general_http_client)

    diadoc_service = providers.Factory(DiadocService)

    sms_service = providers.Factory(
        SmsService, http_client=general_http_client, base_url=SMS_URL, login=SMS_LOGIN, password=SMS_PASSWORD
    )

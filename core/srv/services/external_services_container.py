"""Контейнер для внешних сервисов с dependency injection."""

from dependency_injector import containers, providers

from core.srv.config import (
    DIADOC_CLIENT_ID,
    DIADOC_LOGIN,
    DIADOC_MY_BOX_ID,
    DIADOC_PASSWORD,
    LKP_CORPORTAL_AUTHORIZATION,
    SMS_LOGIN,
    SMS_PASSWORD,
    SMS_URL,
    TOKEN_DADATA,
)
from core.srv.services.corportal_service import CorPortalService
from core.srv.services.dadata_service import DaDataService
from core.srv.services.diadoc_service import DiadocService
from core.srv.services.http_client_adapter import HttpClientAdapter
from core.srv.services.idoc_service import IdocService
from core.srv.services.sms_service import SmsService


class ExternalServicesContainer(containers.DeclarativeContainer):
    """Контейнер для внешних сервисов с dependency injection."""

    # HTTP-клиенты со специфичными конфигурациями
    corportal_http_client = providers.Factory(
        HttpClientAdapter, headers={"Authorization": f"Basic {LKP_CORPORTAL_AUTHORIZATION}"}
    )

    dadata_http_client = providers.Factory(
        HttpClientAdapter,
        headers={
            "Authorization": f"Token {TOKEN_DADATA}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )

    # Общий HTTP-клиент для других сервисов
    general_http_client = providers.Factory(HttpClientAdapter)

    # Внешние сервисы
    corportal_service = providers.Factory(CorPortalService, http_client=corportal_http_client)

    dadata_service = providers.Factory(DaDataService, http_client=dadata_http_client)

    idoc_service = providers.Factory(IdocService)

    diadoc_service = providers.Factory(
        DiadocService,
        http_client=general_http_client,
        client_id=DIADOC_CLIENT_ID,
        login=DIADOC_LOGIN,
        password=DIADOC_PASSWORD,
        box_id=DIADOC_MY_BOX_ID,
    )

    sms_service = providers.Factory(
        SmsService, http_client=general_http_client, base_url=SMS_URL, login=SMS_LOGIN, password=SMS_PASSWORD
    )

from dependency_injector import containers, providers
from core.srv.func.http_client import AsyncBaseApi
from core.srv.messages_log import MessagesLog
from core.srv.services.client_1c.services.client_1c import Client1cService
from core.srv.config import LKP_AUTHORIZATION


class Client1cContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Client1C"""

    service = providers.Singleton(
        Client1cService,
        authorization=f'Basic {LKP_AUTHORIZATION}',
        api_client=AsyncBaseApi(),
        logger=MessagesLog()
    )

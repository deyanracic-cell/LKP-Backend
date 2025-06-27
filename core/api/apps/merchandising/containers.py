from dependency_injector import containers, providers

from core.api.apps.comm.containers import CommContainer
from core.api.apps.merchandising.services.v1.employee import MerchandiserServiceImpl
from core.srv.services.client_1c.containers import Client1cContainer


class MerchandisingContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Merchandising"""

    merchandiser_employee_service = providers.Singleton(
        MerchandiserServiceImpl,
        _client1C=Client1cContainer.service,
        _comm_service=CommContainer.comm_service,
    )

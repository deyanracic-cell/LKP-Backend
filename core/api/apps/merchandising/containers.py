from dependency_injector import containers, providers

from core.api.apps.merchandising.services.v1.employee import MerchandiserServiceImpl
from core.srv.services.client_1c.containers import Client1cContainer


class MerchandisingContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Merchandising"""

    wiring_config = containers.WiringConfiguration(packages=[".routers"])
    merchandiser_employee_service = providers.Factory(
        MerchandiserServiceImpl, _client1c=Client1cContainer.service, _base_url="/merchandising/merchandisers/"
    )

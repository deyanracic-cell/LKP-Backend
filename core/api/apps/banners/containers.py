from dependency_injector import containers, providers

from core.api.apps.banners.service_v1 import BannersService


class BannersContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Banners"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    banners_service = providers.Factory(BannersService)

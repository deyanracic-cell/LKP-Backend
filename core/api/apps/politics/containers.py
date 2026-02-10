from dependency_injector import containers, providers

from core.api.apps.politics.service_v1 import PoliticsService


class PoliticsContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Politics."""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    politics_service = providers.Factory(PoliticsService)

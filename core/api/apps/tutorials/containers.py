from dependency_injector import containers, providers

from core.api.apps.tutorials.service_v1 import TutorialsService


class TutorialsContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Banners"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    tutorials_service = providers.Factory(TutorialsService)

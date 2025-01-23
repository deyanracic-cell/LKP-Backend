from dependency_injector import containers, providers

from core.api.apps.instructions.service_v1 import InstructionsService


class InstructionsContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Instructions"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    instructions_service = providers.Factory(InstructionsService)

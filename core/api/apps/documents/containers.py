from dependency_injector import containers, providers

from core.api.apps.documents.service_v1 import DocumentsService


class DocumentsContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Documents"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    documents_service = providers.Factory(DocumentsService)

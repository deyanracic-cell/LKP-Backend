"""
Dependency injection контейнеров для сервисов документов
"""

from dependency_injector import containers, providers

from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.documents.services import DocumentCodeMappingService


class DocumentsContainer(containers.DeclarativeContainer):
    """Контейнер для сервисов документов"""

    _core = providers.Container(ServiceCoreContainer, app_name=providers.Object("Documents"))

    document_code_mapping_service = providers.Factory(
        DocumentCodeMappingService,
        app_logger=_core.app_logger,
    )

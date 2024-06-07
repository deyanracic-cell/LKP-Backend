from dependency_injector import containers, providers
from dependency_injector.providers import Provider

from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.excel.services import ExcelReaderServiceImpl, ExcelReaderService


class ExcelAppContainer(containers.DeclarativeContainer):
    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("ExcelUpload")
    )

    service: Provider[ExcelReaderService] = providers.Singleton(
        ExcelReaderServiceImpl,
        app_logger=_core.app_logger
    )

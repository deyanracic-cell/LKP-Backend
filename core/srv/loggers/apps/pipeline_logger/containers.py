from dependency_injector import containers, providers

from core.srv.loggers.apps.pipeline_logger.services import PipelineLoggerService
from core.srv.loggers.loggers import AppLogger


class CoreContainer(containers.DeclarativeContainer):
    app_name = providers.Dependency(instance_of=str, default="__no_name__")

    logger_context = providers.Dependency()

    app_logger = providers.Factory(
        AppLogger,
        name=app_name.provided,
        context=logger_context,
    )


class PipelineLoggerAppContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения"""

    app_name = providers.Dependency(instance_of=str, default="__no_name__")

    logger_context = providers.Dependency()

    core = providers.Container(
        CoreContainer,
        app_name=app_name,
        logger_context=logger_context,
    )

    service = providers.Factory(
        PipelineLoggerService,
        _app_logger_factory=core.app_logger.provider,

        app_logger=core.app_logger,
    )

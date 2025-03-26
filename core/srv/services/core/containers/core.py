from dependency_injector import containers, providers

from core.srv.loggers.loggers import AppLogger


class ServiceCoreContainer(containers.DeclarativeContainer):
    """
    Контейнер сервиса
    """

    app_name = providers.Dependency(instance_of=str, default="__no_name__")

    app_logger = providers.Factory(
        AppLogger,
        name=app_name.provided,
        # метка, чтоб однозначно определить, что лог-запись относится к сервисному слою
        is_services=True,
    )

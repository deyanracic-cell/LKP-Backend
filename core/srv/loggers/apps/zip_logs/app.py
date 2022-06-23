from core.srv.loggers.apps.zip_logs.services.by_name import ZipLogsByNameService


class ZipLogsApp:
    """Приложение по архивации ротационных логов"""

    by_name_service_class = ZipLogsByNameService

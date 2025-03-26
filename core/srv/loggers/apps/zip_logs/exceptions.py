class BaseZipLogsException(Exception):
    """Базовое исключения приложения по архивации логов"""

    pass


class NotFoundRotatedLogFilesException(BaseZipLogsException):
    """Не найдены ротационные лог файлы для архивации"""

    pass

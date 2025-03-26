class BaseRotateLogsException(Exception):
    """Базовое исключения приложения по ротации логов"""

    pass


class NotFoundLogFilesException(BaseRotateLogsException):
    """Не найдены лог файлы для ротации"""

    pass

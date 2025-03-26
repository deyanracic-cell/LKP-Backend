class BasePipelineLoggerException(Exception):
    """Базовое исключение pipeline логгера"""

    pass


class DuplicateHandlerAddingException(BasePipelineLoggerException):
    """Попытка добавить уже добавленный обработчик"""

    pass

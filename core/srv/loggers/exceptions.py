class BaseLoggerException(Exception):
    """Базовое исключение логгера"""

    pass


class ShadowingLoggerRequiredFieldsException(BaseLoggerException):
    """Затенение обязательных полей логгера при инициализации"""

    pass

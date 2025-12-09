class PriceChangeException(Exception):
    """Базовая ошибка сервиса"""


class PriceChangeClosedException(PriceChangeException):
    """Исключение для случая, когда заявка закрыта для редактирования"""


class ApplicationSendException(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"{status_code}: {detail}")


class ApplicationGetException(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"{status_code}: {detail}")


class ValidationException(Exception):
    """Исключение для ошибок валидации данных"""


class ExternalServiceException(Exception):
    """Исключение для ошибок внешних сервисов"""

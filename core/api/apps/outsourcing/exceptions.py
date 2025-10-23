class OutsourcingException(Exception):
    """Базовая ошибка сервиса"""

    pass


class OutsourcingBadStatusException(OutsourcingException):
    """Проблемные статусы сотрудников"""

    pass


class OutsourcingManyPassportException(OutsourcingException):
    """Несколько строк с одинаковым паспортом в файле Excel"""

    pass


class OutsourcingErrorCheckBNSException(OutsourcingException):
    """Ошибка при проверке сотрудника в СБ"""

    pass


class OutsourcingNotValidExcelException(OutsourcingException):
    """Ошибка не валидных данных сотрудника"""

    pass


class ExternalServiceException(Exception):
    """Исключение для ошибок внешних сервисов"""


class OutsourcingExcelValidateException(OutsourcingException):
    """Не заполнены обязательные поля"""

    default_message = "Не заполнены все обязательные поля"

    def __init__(self, *args: object) -> None:
        if args or self.default_message is None:
            super().__init__(*args)
        else:
            super().__init__(self.default_message)

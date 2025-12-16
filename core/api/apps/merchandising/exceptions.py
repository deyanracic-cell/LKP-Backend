class MerchandisingException(Exception):
    """Базовая ошибка сервиса"""

    pass


class MerchandiserEmployeeNotFoundException(MerchandisingException):
    """Ошибка нахождения сотрудника"""

    pass


class MerchandiserEmployeeValidationException(MerchandisingException):
    """Ошибка при проверке сотрудника в СБ"""

    pass


class MerchandiserEmployeePhotoException(MerchandisingException):
    """Ошибка при проверке сотрудника в СБ"""

    pass


class ExternalServiceException(MerchandisingException):
    """Исключение для ошибок внешних сервисов"""

    pass

class InvoicesException(Exception):
    """Базовая ошибка сервиса"""

    pass


class RegisterWithoutStatusException(Exception):
    """Если у заявки нет status"""

    pass


class RegisterWithoutIdException(Exception):
    """Если у заявки нет id"""

    pass

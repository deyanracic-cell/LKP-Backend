class AuthException(Exception):
    """Базовая ошибка сервиса"""

    pass


class PortalCheckException(AuthException):
    """Базовая ошибка проверки портала"""

    pass


class WaresGroupsException(PortalCheckException):
    """Ошибка проверки эндпоинта waresGroups.php"""

    pass


class RegistrationSupplierException(PortalCheckException):
    """Ошибка проверки эндпоинта registrationSupplier.php"""

    pass


class FormSupplierException(PortalCheckException):
    """Ошибка проверки эндпоинта formSupplier.php"""

    pass


class CheckSupplierException(PortalCheckException):
    """Ошибка проверки эндпоинта checkSupplier.php"""

    pass


class CheckFormException(PortalCheckException):
    """Ошибка проверки эндпоинта checkForm.php"""

    pass

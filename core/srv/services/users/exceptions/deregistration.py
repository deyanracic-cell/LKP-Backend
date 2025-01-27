from core.srv.services.users.exceptions.base import BaseUserException


class BaseUserDeregistrationException(BaseUserException):
    """Базовое исключение исключения пользователя из программы лояльности (ПЛ)"""

    pass


class UserDeregistrationCodeVerificationException(BaseUserDeregistrationException):
    """Ошибка при проверке кода подтверждения на исключение пользователя из ПЛ"""

    pass


class UserDeregistrationProcessingException(BaseUserDeregistrationException):
    """Ошибка при исключении пользователя из ПЛ в процессинге"""

    pass

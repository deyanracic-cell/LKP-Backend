from core.srv.services.security.exceptions import BaseSecurityException


class NoUserDataInPayloadException(BaseSecurityException):
    """В payload декодированного токена нет идентификатора пользователя"""

    pass


class WrongUserDataInPayloadException(BaseSecurityException):
    """Неверные данные пользователя в payload (не удалось найти пользователя)"""

    pass


class WrongUserLoginException(BaseSecurityException):
    """Неверный логин пользователя"""

    pass


class UserPasswordVerificationException(BaseSecurityException):
    """Пароль пользователя не прошел проверку на валидность"""

    pass

from core.srv.services.security.exceptions import BaseSecurityException


class NoTokenException(BaseSecurityException):
    """Нет токена для обработки"""

    pass


class WrongFullTokenException(BaseSecurityException):
    """Полный токен (схема + токен) не является таковым"""

    pass


class UnsupportedAuthSchemaException(BaseSecurityException):
    """Неверная схема аутентификации токена"""

    pass


class TokenDecodeException(BaseSecurityException):
    """Базовая ошибка при декодировании токена"""

    pass


class TokenIsExpiredException(TokenDecodeException):
    """Время действия токена истекло"""

    pass


class NotExpectedTokenTypeException(TokenDecodeException):
    """Не ожидаемый тип токена в payload"""

    pass


class CriticalTokenSecurityException(TokenDecodeException):
    """Критическая ошибка безопасности токена"""

    pass


class NoAuthHeaderInRequestException(BaseSecurityException):
    """В запросе нет заголовка аутентификации"""

    pass


class NoAuthCookieInRequestException(BaseSecurityException):
    """В запросе нет куков аутентификации"""

    pass

from core.srv.services.users.exceptions import BaseUserException


class UserProcessingException(BaseUserException):
    """Произошла ошибка при работе с процессингом"""

    pass


class UserProcessingRejectSubException(UserProcessingException):
    """Произошла ошибка при отмене подписки"""

    pass

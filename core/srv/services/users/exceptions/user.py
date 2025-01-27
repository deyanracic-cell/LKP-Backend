from core.srv.services.users.exceptions import BaseUserException


class UserNotFoundException(BaseUserException):
    """Пользователь не найден"""

    pass

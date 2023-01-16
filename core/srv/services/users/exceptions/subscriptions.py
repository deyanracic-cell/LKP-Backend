from core.srv.services.users.exceptions.base import BaseUserException


class BaseUserSubscriptionsException(BaseUserException):
    """Базовое исключение сервиса работы с подписками пользователя"""


class ChangeUserSubscriptionsException(BaseUserSubscriptionsException):
    """Ошибка при изменении подписок пользователя"""

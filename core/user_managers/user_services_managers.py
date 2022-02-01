from typing import List

from core.auth.models import Service, User
from core.srv.db.mongodb import engine


class UserServiceManager:
    """
    Класс для работы с сервисами и ролями пользователя
    """

    def __init__(self, new_services: List[str], user: User):
        self._new_services = new_services
        self._user = user
        self._roles = []

    @property
    def new_services(self):
        return self._new_services

    @new_services.setter
    def new_services(self, services):
        self._new_services = services

    @property
    def user(self):
        return self._user

    @user.setter
    def user(self, user):
        self._user = user

    async def join_new_and_old_services(self):
        """
        Метод для объединения сервисов пользователя
        """
        for old_serv in self._user.services:
            if old_serv not in self._new_services:
                self._user.services.remove(old_serv)
        self._user.services = list({*self._user.services, *self._new_services})

    async def save_user(self):
        """
        Метод сохранения пользователя после объединения
        """
        await engine.save(self._user)

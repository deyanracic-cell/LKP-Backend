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

    async def _join_new_and_old_services(self):
        """
        Метод для объединения сервисов пользователя
        """
        for old_serv in self._user.services:
            if old_serv not in self._new_services:
                self._user.services.remove(old_serv)
        self._user.services = list({*self._user.services, *self._new_services})

    async def _save_new_services(self):
        """
        Сохранение сервисов в отдельные модели
        """
        for new_serv in self._new_services:
            engine.save(Service(name=new_serv))


    async def _save_user(self):
        """
        Метод сохранения пользователя после объединения
        """
        await engine.save(self._user)

    async def start_join_serv_and_save_user(self):
        """
        Запуск алгоритма работы с сервисами
        """
        await self._join_new_and_old_services()
        await self._save_new_services()
        await self._save_user()


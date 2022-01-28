from typing import List

from core.auth.models import Service, User
from core.srv.db.mongodb import engine


class UserServiceManager:
    """
    Класс для работы с сервисами и ролями пользователя
    """

    def __init__(self, new_services: List[Service], user: User):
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

    def _services_roles_gen(self):
        for new_serv in self._new_services:
            for r in new_serv.roles:
                yield r

    async def join_new_and_old_services(self):
        """
        Метод для объединения сервисов
        """
        for serv in self._user.services:
            old_serv = await engine.find_one(Service, Service.name == serv)
            for new_serv_name in self._new_services:
                new_serv = await engine.find_one(Service, Service.name == str(new_serv_name))
                if not new_serv:
                    new_serv = await engine.save(Service(name=new_serv_name))
                if old_serv.name != new_serv.name:
                    self._user.services.remove(old_serv.name)
        await engine.save(self._user)

from typing import List

from core.auth.models import Service, User
from core.srv.db.mongodb import engine


class UserServiceManager:
    """
    Класс для работы с сервисами пользователя
    """

    def __init__(self, new_services: List[str], user: User):
        self._new_services = new_services
        self._user = user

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

    def _exclude_services_gen(self):
        """
        Исключение старых сервисов
        """
        for old_serv in self._user.services:
            if old_serv in self._new_services:
                yield old_serv

    async def _join_new_and_old_services(self):
        """
        Метод для объединения сервисов пользователя
        """
        self._user.services = list({*list(self._exclude_services_gen()), *self._new_services})

    async def _save_new_services(self):
        """
        Сохранение сервисов в отдельные модели
        """
        new_services = []
        for new_serv in self._new_services:
            serv = await engine.find_one(Service, new_serv == Service.name)
            if not serv:
                new_services.append(Service(name=new_serv))
        await engine.save_all(new_services)

    async def _set_roles_by_services(self):
        """
        Установка ролей пользователю по сервисам
        """

        new_user_role = []
        for new_serv in self._user.services:
            serv = await engine.find_one(Service, Service.name == new_serv)
            if serv:
                new_user_role.extend(serv.roles)
        self._user.roles = new_user_role

    async def get_started_with_services(self):
        """
        Алгоритм объединяющий новые сервисы со старыми, добавляющий роли по новым сервисам
        """
        await self._join_new_and_old_services()
        await self._save_new_services()
        await self._set_roles_by_services()


class UserServiceRoleDBManger:
    """
    Класс для взаимодействия ролей и сервисов пользователя
    """

    def __init__(self, new_services: List[str], user: User):
        self._new_services = new_services
        self._user = user
        self._roles = []

    def delete_services_of_user(self):
        """
        Удалить сервисы пользователя
        """
        pass

    def change_user_roles_by_service(self):
        """
        Метод для обновления ролей по сервису
        """
        # {
        #     services: {$ in: ["test"]}
        # }
        # {
        #   $set: {roles: {
        #                     "$concatArrays": [new_roles, "$roles"],
        #                 }}
        # }

        pass

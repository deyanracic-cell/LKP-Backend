from typing import List

from core.api.apps.auth.models import Role, Service, User
from core.api.apps.user_managers.pipelines import get_user_roles_pipeline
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
        if self._user.services:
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

    async def _get_excluded_roles(self):
        excluded_roles = []
        if self._user.roles:
            for role in self._user.roles:
                role = await engine.find_one(Role, Role.id == role)
                if role.excluded:
                    # if role.name == "admin" or role.name == "comm" or role.name == 'user_handlers':
                    excluded_roles.append(role.id)
        return excluded_roles

    async def _set_roles_by_services(self):
        """
        Установка ролей пользователю по сервисам
        """

        new_user_role = []
        for new_serv in self._user.services:
            serv = await engine.find_one(Service, Service.name == new_serv)
            if serv:
                new_user_role.extend(serv.roles)

        excluded_roles = await self._get_excluded_roles()
        self._user.roles = list({*excluded_roles, *new_user_role})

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

    def __init__(self, service: Service, new_roles: list):
        self.service = service
        self._new_roles = new_roles

    async def delete_services_of_user(self):
        """
        Удалить сервисы пользователя
        """

        collection = engine.get_collection(User)
        collection.update_many(
            {"services": {"$in": [self.service.name]}},
            [
                {
                    "$addFields": {
                        "services": {
                            "$filter": {
                                "input": "$services",
                                "as": "services",
                                "cond": {"$ne": [self.service.name, "$$services"]},
                            }
                        },
                    }
                }
            ],
        )

    async def change_user_roles_by_service_v1(self):
        """
        Метод для обновления ролей по сервису, медленная версия, без выгрузки в память
        """
        # ToDo Может работать быстрее если использовать update_many
        collection = engine.get_collection(User)
        users = await engine.find(User, User.services.in_([self.service.name]))

        for user in users:
            roles = []
            for serv_name in user.services:
                if serv_name != self.service.name:
                    service = await engine.find_one(Service, Service.name == serv_name)
                    if service:
                        roles = list({*service.roles, *roles})

            collection.update_one({"_id": user.login}, {"$set": {"roles": list({*self._new_roles, *roles})}})

    async def change_user_roles_by_service_v2(self):
        """
        Метод для обновления ролей по сервису, через пайплайн, с выгрузкой в память
        """
        # ToDo Требуется доработка, может работать быстрее и без выгрузки в память если использовать update_many
        #  или использовать { '$out': "user"} при версии совместимости 4.4
        collection = engine.get_collection(User)

        docs = await collection.aggregate(get_user_roles_pipeline(self.service.name)).to_list(length=None)

        await engine.save_all([User.parse_doc(d) for d in docs])

    async def change_user_roles_by_service_v3(self):
        """
        Просто метод для обновления ролей по сервису, не учитывает наличие ролей в других сервисах, но работает быстро
        """
        collection = engine.get_collection(User)

        collection.update_many({"services": {"$in": [self.service.name]}}, {"$set": {"roles": self._new_roles}})

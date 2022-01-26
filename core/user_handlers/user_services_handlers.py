from typing import List

from core.auth.models import Service, User
from core.srv.db.mongodb import engine


class UserServiceHandler:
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

    @staticmethod
    def get_role_ids(roles):
        return [r.id for r in roles]

    def join_new_and_old_services_gen(self):
        """
        Метод для объединения ролей пришедших из 1с и сохраненных в бд, с учетом удаления сервисов
        """
        for serv in self._user.services:
            for new_serv in self._new_services:
                # найти сервис
                if serv.name == new_serv.name:
                    yield Service(name=serv.name, roles=[*serv.roles, *self.get_role_ids([r for r in new_serv.roles])])

    def set_new_roles(self):
        """
        Установка значения ролей
        """
        self._user.roles = list(self.join_new_and_old_services_gen())


class UserServiceDBHandler:
    def __init__(self, user_service_handler: UserServiceHandler):
        self._user_service_handler = user_service_handler

    async def save_user_with_new_roles(self):
        self._user_service_handler.set_new_roles()
        engine.save(self._user_service_handler.user)


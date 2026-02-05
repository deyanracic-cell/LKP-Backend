import abc
from typing import List, Optional

from tzlocal import get_localzone

from core.api.apps.auth.models import Role, User
from core.api.apps.customer.models import Customer
from core.api.apps.user_managers.schemas.responses import (
    NewUserEmailScheme,
    NewUserScheme,
    UserAccessGroupsOperationsScheme,
    UserCheckDataScheme,
)
from core.api.apps.user_managers.user_managers import (
    RolesUserManager,
    User1CApiManager,
    User1CApiManagerException,
    UserDBManagerForApi,
)
from core.srv.db.mongodb import engine
from core.srv.services.protocols import Client1cProtocol


class AbstractUserManagers(abc.ABC):
    _client1c_service: Client1cProtocol

    @abc.abstractmethod
    async def create_users_handler(self, users_data: List[NewUserScheme]) -> User:
        """Метод для Создать пользователя"""

    @abc.abstractmethod
    async def update_user_handler(self, users_data: NewUserScheme):
        """Метод для Обновить пользователя"""

    @abc.abstractmethod
    async def update_users_handler(self, users_data: List[NewUserScheme]):
        """Метод для Обновить нескольких пользователей"""

    @abc.abstractmethod
    async def update_user_access_groups_handler(self, users_data: List[UserAccessGroupsOperationsScheme]):
        """Метод для Обновить права пользователей (массовая операция)"""

    @abc.abstractmethod
    async def check_users_handler(
        self, supplier_code: str, current_user: Optional[User] = None
    ) -> List[UserCheckDataScheme]:
        """Метод для проверки пользователей по коду поставщика (Customer.code)"""


class UserManagersService(AbstractUserManagers):

    def __init__(self, client1c_service: Client1cProtocol):
        self._client1c_service = client1c_service

    async def create_users_handler(self, users_data=None):
        user_suppliers_db_handler = UserDBManagerForApi()
        user_suppliers_db_handler.users_data = [NewUserEmailScheme(**dict(user_data)) for user_data in users_data]
        return await user_suppliers_db_handler.create_users()

    async def update_user_handler(self, user_data=None):
        user_suppliers_db_handler = UserDBManagerForApi(user_data=NewUserEmailScheme(**dict(user_data)))
        await user_suppliers_db_handler.update_user()

    async def update_users_handler(self, users_data=None):
        user_suppliers_db_handler = UserDBManagerForApi()
        user_suppliers_db_handler.users_data = [NewUserEmailScheme(**dict(user_data)) for user_data in users_data]
        return await user_suppliers_db_handler.update_users()

    async def update_user_access_groups_handler(self, users_data: List[UserAccessGroupsOperationsScheme] = None):
        """Обработка обновления групп доступа для нескольких пользователей"""
        if not users_data:
            return

        user_1c_api = User1CApiManager(self._client1c_service)

        for user_data in users_data:
            user = await RolesUserManager.find_user_by_email(user_data.email)
            RolesUserManager.check_missing_user(user)

            try:
                await user_1c_api.send_access_groups_to_1c_sync(user, user_data.operations)
            except User1CApiManagerException as e:
                raise Exception(f"Failed to update access groups in 1C: {e.txt}")
            except Exception as e:
                raise Exception(f"Failed to update access groups in 1C: {str(e)}")

    async def check_users_handler(
        self, supplier_code: str, current_user: Optional[User] = None
    ) -> List[UserCheckDataScheme]:
        """Проверка пользователей по коду контрагента (Customer.code)"""
        # Найти Customer по коду
        customer = await engine.find_one(Customer, Customer.code == supplier_code)
        if not customer:
            raise ValueError(f"Customer with code {supplier_code} not found")

        # Поиск пользователей, у которых есть ссылка на этого Customer
        users = await engine.find(
            User,
            {
                "customers": customer.id,
            },
        )

        result = []
        for user in users:
            # Извлечение компонентов имени
            name_parts = (user.name or "").split() if user.name else []
            surname = name_parts[0] if len(name_parts) > 0 else ""
            firstname = name_parts[1] if len(name_parts) > 1 else ""
            patronymic = name_parts[2] if len(name_parts) > 2 else ""

            # Получение даты авторизации из поля authorized_at или ObjectId
            authorized_at: Optional[str] = None
            if user.authorized_at:
                authorized_at = user.authorized_at.strftime("%d.%m.%Y")
            else:
                # Запасной вариант: получаем дату создания из ObjectId
                try:
                    # В ODMantic id доступен через атрибут модели
                    if hasattr(user, "id") and user.id and hasattr(user.id, "generation_time"):
                        auth_dt = user.id.generation_time.astimezone(get_localzone()).replace(tzinfo=None)
                        authorized_at = auth_dt.strftime("%d.%m.%Y")
                except (AttributeError, TypeError):
                    # Если не удалось получить дату из ObjectId, оставляем None
                    pass

            # Получение названия компании из Customer
            company_name = customer.name

            # Получение названий ролей
            role_names = []
            if user.roles:
                for role_id in user.roles:
                    role = await engine.find_one(Role, Role.id == role_id)
                    if role:
                        role_names.append(role.name)

            # Получение сервисов пользователя
            services = []
            if user.services:
                if isinstance(user.services, list):
                    services = [
                        s if isinstance(s, str) else (s.name if hasattr(s, "name") else str(s)) for s in user.services
                    ]
                elif isinstance(user.services, dict):
                    services = list(user.services.keys())

            # Определение, является ли этот пользователь текущим
            is_current_user = False
            if current_user:
                # В ODMantic для User primary_field - это login, поэтому сравниваем по login
                is_current_user = user.login == current_user.login

            # Проверка, является ли пользователь главным для данного контрагента
            is_main_user = customer.main_user_id == user.login if customer.main_user_id else False

            user_data = UserCheckDataScheme(
                user=user.name or "",
                id=user.UUID or "",
                inn=user.inn or "",
                name=company_name,
                firstname=firstname,
                surname=surname,
                patronymic=patronymic,
                phone=user.phone or "",
                email=user.email or user.login,
                main_user=is_main_user,
                authorized_at=authorized_at,
                roles=role_names,
                services=services,
                currentUser=is_current_user,
            )
            result.append(user_data)

        return result

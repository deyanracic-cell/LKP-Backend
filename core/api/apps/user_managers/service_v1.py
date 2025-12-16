import abc
from datetime import datetime
from typing import List, Optional

from tzlocal import get_localzone

from core.api.apps.auth.models import User
from core.api.apps.user_managers.schemas.responses import (
    NewUserEmailScheme,
    NewUserScheme,
    UserAccessGroupsOperationsScheme,
    UserCheckDataScheme,
)
from core.api.apps.user_managers.user_managers import RolesUserManager, UserDBManagerForApi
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
    async def update_user_access_groups_handler(self, users_data: UserAccessGroupsOperationsScheme):
        """Метод для Обновить права пользователя"""

    @abc.abstractmethod
    async def check_users_handler(self, supplier_id: int, inn: str) -> List[UserCheckDataScheme]:
        """Метод для проверки пользователей по ID поставщика и ИНН"""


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

    async def update_user_access_groups_handler(self, user_data=None):
        adding_roles_user_handler = RolesUserManager(user_data=user_data)
        await adding_roles_user_handler.update_user_access_groups()

    async def check_users_handler(self, supplier_id: int, inn: str) -> List[UserCheckDataScheme]:
        """
        Check users by supplier ID and INN.

        Args:
            supplier_id: Supplier ID to filter users
            inn: INN to filter users

        Returns:
            List of users matching criteria
        """
        # Find users with matching INN and supplier ID
        users = await engine.find(
            User,
            {
                "inn": inn,
                "suppliers.supplier_code": supplier_id,
                "roles": {"$exists": True, "$ne": []},  # Has roles
            },
        )

        result = []
        for user in users:
            # Extract name components - assuming name is full name
            name_parts = (user.name or "").split() if user.name else []
            surname = name_parts[0] if len(name_parts) > 0 else ""
            firstname = name_parts[1] if len(name_parts) > 1 else ""
            patronymic = name_parts[2] if len(name_parts) > 2 else ""

            # Get authorization date from ObjectId creation time
            authorization_date: Optional[str] = None
            if hasattr(user.id, "generation_time"):
                auth_dt = user.id.generation_time.astimezone(get_localzone()).replace(tzinfo=None)
                authorization_date = auth_dt.strftime("%d.%m.%Y")

            # Get company name from suppliers or current_supplier
            company_name = ""
            if user.current_supplier and isinstance(user.current_supplier, dict):
                company_name = user.current_supplier.get("name", "") or user.current_supplier.get("value", "")
            elif user.suppliers:
                for supplier in user.suppliers:
                    if isinstance(supplier, dict):
                        if supplier.get("supplier_code") == supplier_id or supplier.get("id") == supplier_id:
                            company_name = supplier.get("value", "")
                            break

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
                main_user=user.main_user or False,
                authorization_date=authorization_date,
            )
            result.append(user_data)

        return result

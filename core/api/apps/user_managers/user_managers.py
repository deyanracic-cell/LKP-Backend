from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

from loguru import logger
from odmantic import query
from starlette.exceptions import HTTPException

from core.api.apps.auth.models import User
from core.api.apps.customer.models import Customer
from core.api.apps.user_managers.models import AccessGroupOperation, Supplier
from core.api.apps.user_managers.schemas.responses import (
    AccessGroupOperationScheme,
    NewUserEmailScheme,
    NewUserFor1CScheme,
    NewUserScheme,
    UpdateUserScheme,
    UserAccessGroupsOperations1CScheme,
    UserAccessGroupsOperationsScheme,
)
from core.srv.config import LKP_1C_URL
from core.srv.db.mongodb import engine
from core.srv.messages_log import MessagesLog
from core.srv.services.protocols import Client1cProtocol

# ToDo Необходимо все роуты заявязать на зависимость от сервиса. В серисе будет клиент 1С
from core.srv.services.tasks.containers import (
    UpdateAccessGroupsIn1CTasksContainer,
    UpdateUserIn1CTasksContainer,
    UploadUserTo1CTasksContainer,
)
from core.srv.services.tasks.exceptions import OutdatedTaskException
from core.srv.services.tasks.models import UpdateAccessGroupIn1CTaskData, UploadUserTo1CTaskData
from core.srv.services.tasks.services import TasksService


class UserDBManagerForApi:
    """
    Класс для сохранения пользователей через API
    """

    _upload_user_tasks_service: TasksService = UploadUserTo1CTasksContainer().service()
    _update_user_tasks_service: TasksService = UpdateUserIn1CTasksContainer().service()

    @property
    def user_data(self):
        return self._user_data

    @user_data.setter
    def user_data(self, user_data: NewUserEmailScheme | UpdateUserScheme):
        self._user_data = user_data

    @property
    def users_data(self):
        return self._users_data

    @users_data.setter
    def users_data(self, users_data: List[NewUserEmailScheme | UpdateUserScheme]):
        self._users_data = users_data

    def __init__(
        self,
        user_data: NewUserEmailScheme | UpdateUserScheme = None,
        users_data: List[NewUserEmailScheme | UpdateUserScheme] = None,
    ):
        self._user_data = user_data
        self._users_data = users_data

    async def find_user_by_email(self):
        """
        Найти пользователя по почте
        """
        return await engine.find_one(
            User,
            query.or_(User.login == self._user_data.email.lower(), User.email == self._user_data.email),
        )

    async def add_customers(self, user):
        """
        Добавление контрагентов (Customer) пользователю через supplier_codes.

        Добавляет контрагента только если supplier_codes задан и контрагент еще не в списке.
        Также для обратной совместимости обновляет User.suppliers (устаревшее поле).
        """
        if not self._user_data.supplier_codes:
            return user

        supplier_code = str(self._user_data.supplier_codes)

        # Найти или создать Customer
        customer = await engine.find_one(Customer, Customer.code == supplier_code)
        if not customer:
            customer = Customer(
                code=supplier_code,
                name=f"Контрагент {supplier_code}",
            )
            await engine.save(customer)

        # Добавляем в customers только если еще нет
        if not user.customers:
            user.customers = []
        if customer.id not in user.customers:
            user.customers.append(customer.id)

        # TODO: Удалить в Release 2.2.37
        # Устаревшее поле: обновляем suppliers для обратной совместимости, будет удалено в Release 2.2.37
        sup_ids = [sup.get("supplier_code") for sup in user.suppliers] if user.suppliers else []
        if supplier_code not in sup_ids:
            if not user.suppliers:
                user.suppliers = []
            user.suppliers.append(Supplier(supplier_code=supplier_code))

        return user

    @staticmethod
    async def check_for_user(user):
        """
        Проверка наличия пользователя
        """

        db_user = await engine.find_one(User, User.email == user.email)
        if db_user:
            raise ValueError("Пользователь с таким email уже существует")

    @staticmethod
    async def check_missing_user(user):
        """
        Проверка отсутствия пользователя
        """
        db_user = await engine.find_one(User, User.email == user.email)
        if not db_user:
            raise ValueError("Пользователя с таким email не существует")

    async def update_user(self):
        """Метод для изменения пользователя"""
        user = await self.find_user_by_email()
        await self.check_missing_user(user)

        # Обновляем только переданные поля
        if self._user_data.password is not None:
            user.hashed_password = self._user_data.password
        if self._user_data.full_name is not None:
            user.name = self._user_data.full_name
        if self._user_data.phone is not None:
            user.phone = self._user_data.phone
        if self._user_data.questionnaire_required is not None:
            user.questionnaire_required = self._user_data.questionnaire_required
        if self._user_data.inn is not None:
            user.inn = self._user_data.inn
        if self._user_data.type is not None:
            user.type = self._user_data.type
        if self._user_data.group is not None:
            user.group = self._user_data.group

        # Добавляем контрагента если supplier_codes передан и его нет в списке
        user = await self.add_customers(user)

        # Обработка services
        if self._user_data.services is not None:
            user.services = self._user_data.services

        # Обработка main_user
        if self._user_data.main_user is not None and self._user_data.supplier_codes:
            supplier_code = str(self._user_data.supplier_codes)
            customer = await engine.find_one(Customer, Customer.code == supplier_code)
            if customer:
                if self._user_data.main_user:
                    customer.main_user_id = user.login
                else:
                    if customer.main_user_id == user.login:
                        customer.main_user_id = None
                await engine.save(customer)

        res = await engine.save(user)
        if res:
            await self._update_user_tasks_service.add(UploadUserTo1CTaskData(user_login=user.login))

        return res

    async def update_users(self):
        """Метод для изменения нескольких пользователей"""
        users_list = []
        customers_to_save = []

        for user_data in self._users_data:
            self._user_data = user_data
            user = await self.find_user_by_email()
            await self.check_missing_user(user)

            # Обновляем только переданные поля
            if user_data.password is not None:
                user.hashed_password = user_data.password
            if user_data.full_name is not None:
                user.name = user_data.full_name
            if user_data.phone is not None:
                user.phone = user_data.phone
            if user_data.questionnaire_required is not None:
                user.questionnaire_required = user_data.questionnaire_required
            if user_data.inn is not None:
                user.inn = user_data.inn
            if user_data.type is not None:
                user.type = user_data.type
            if user_data.group is not None:
                user.group = user_data.group

            # Добавляем контрагента если supplier_codes передан и его нет в списке
            user = await self.add_customers(user)

            # Обработка services
            if user_data.services is not None:
                user.services = user_data.services

            # Обработка main_user
            if user_data.main_user is not None and user_data.supplier_codes:
                supplier_code = str(user_data.supplier_codes)
                customer = await engine.find_one(Customer, Customer.code == supplier_code)
                if customer:
                    if user_data.main_user:
                        customer.main_user_id = user.login
                    else:
                        if customer.main_user_id == user.login:
                            customer.main_user_id = None
                    customers_to_save.append(customer)

            users_list.append(user)

        # Массовое сохранение контрагентов
        if customers_to_save:
            await engine.save_all(customers_to_save)

        # Массовое сохранение пользователей
        result = await engine.save_all(users_list)
        if result:
            for user in users_list:
                await self._update_user_tasks_service.add(UploadUserTo1CTaskData(user_login=user.login))

        return result

    async def create_users(self):
        """
        Метод для создания пользователей.

        Создает пользователей с ссылками на Customer (новый подход) и suppliers (устаревшее поле).
        """
        users_list = []
        for user_data in self._users_data:
            # Устаревшее поле suppliers для обратной совместимости с 1С
            suppliers = [Supplier(supplier_code=str(user_data.supplier_codes))] if user_data.supplier_codes else []

            # Новый подход: создание ссылок на Customer
            customers = []
            if user_data.supplier_codes:
                supplier_code = str(user_data.supplier_codes)
                customer = await engine.find_one(Customer, Customer.code == supplier_code)
                if not customer:
                    # Создаем нового Customer с минимальной информацией
                    customer = Customer(
                        code=supplier_code,
                        name=f"Контрагент {supplier_code}",  # Будет обновлено при синхронизации с 1С
                    )
                    await engine.save(customer)
                customers.append(customer.id)

            self._user_data = user_data
            user = await self.find_user_by_email()
            if user:
                # уже существует
                if user.customers or user.suppliers:
                    raise ValueError("Пользователь с таким email уже существует")

                # обновим контрагентов
                user.customers = customers
                user.suppliers = suppliers
            else:
                # создаем нового
                login = user_data.email.lower()
                current_time = datetime.now()

                user = User(
                    login=login,
                    name=user_data.full_name,
                    customers=customers,  # Новый подход
                    # TODO: Удалить в Release 2.2.37
                    # Устаревшее поле: suppliers для обратной совместимости, будет удалено в Release 2.2.37
                    suppliers=suppliers,
                    hashed_password=user_data.password,
                    email=user_data.email.lower(),
                    phone=user_data.phone,
                    questionnaire_required=user_data.questionnaire_required,
                    services=user_data.services if user_data.services else [],
                    inn=user_data.inn,
                    type=user_data.type,
                    group=user_data.group,
                    created_at=current_time,
                    updated_at=current_time,
                    authorized_at=None,
                )
            users_list.append(user)

        result = await engine.save_all(users_list)
        if result:
            for user in users_list:
                if len(user.suppliers):
                    await self._upload_user_tasks_service.add(UploadUserTo1CTaskData(user_login=user.login))

        return result


@dataclass
class RolesUserManager:
    """
    Класс работы с ролями
    """

    user_data: Optional[UserAccessGroupsOperationsScheme] = None
    _update_access_groups_tasks_service: TasksService = UpdateAccessGroupsIn1CTasksContainer().service()

    @staticmethod
    async def find_user_by_email(email: str):
        """
        Найти пользователя по почте
        """
        return await engine.find_one(User, query.or_(User.login == email.lower(), User.email == email))

    @staticmethod
    def check_missing_user(user):
        if not user:
            raise ValueError("Пользователя с таким email не существует")

    async def update_user_access_groups(self):
        """
        Метод выбора сохранить или удалить права пользователя для API
        """
        user = await self.find_user_by_email(self.user_data.email)
        self.check_missing_user(user)

        access_groups_data = UpdateAccessGroupIn1CTaskData(user_login=user.login)
        for operation in self.user_data.operations:
            access_groups_data.access_group.append(
                AccessGroupOperation(type=operation.type, access_group=operation.access_group)
            )

        await self._update_access_groups_tasks_service.add(access_groups_data)


class User1CApiManagerException(Exception):
    def __init__(self, text):
        self.txt = text


class User1CApiManager:
    """
    Класс для работы с пользователями в 1с
    """

    _upload_user_tasks_service: TasksService = UploadUserTo1CTasksContainer().service()
    _update_user_tasks_service: TasksService = UpdateUserIn1CTasksContainer().service()
    _update_access_groups_tasks_service: TasksService = UpdateAccessGroupsIn1CTasksContainer().service()

    def __init__(self, client1c_service: Client1cProtocol):
        self._client1c = client1c_service
        self.messages_log = MessagesLog()
        self.base_url = f"{LKP_1C_URL}core/"

    @staticmethod
    async def _set_guid_in_user(res: dict, user):
        """
        Установка UUID
        """
        if res.get("guid"):
            user.UUID = res.get("guid")
            await engine.save(user)

    @staticmethod
    def _error_handler(res):
        if not isinstance(res, dict):
            raise User1CApiManagerException("Из 1с получены данные неверного типа")
        if res.get("error"):
            raise User1CApiManagerException(res.get("messages"))

    @staticmethod
    async def _generate_supplier_codes(user: User) -> Optional[List[str]]:
        """Генерация списка кодов поставщиков через Customer с fallback на suppliers."""
        from core.srv.func.customer_helpers import get_user_customer_codes

        try:
            codes = await get_user_customer_codes(user)
            if codes:
                return codes
        except Exception as e:
            logger.warning(f"Не удалось получить коды через Customer для {user.login}: {e}, fallback на suppliers")

        # TODO: Удалить в Release 2.2.37
        # Устаревшее поле: suppliers для обратной совместимости, будет удалено в Release 2.2.37
        supplier_codes: List[str] = []
        if user.suppliers:
            for sup in user.suppliers:
                code = dict(sup).get("supplier_code") or dict(sup).get("id")
                if not code:
                    raise User1CApiManagerException(
                        f"Отсутствует supplier_code/id для пользователя {user.login}: {user.suppliers}"
                    )
                try:
                    supplier_codes.append(str(code))
                except (ValueError, TypeError) as e:
                    raise User1CApiManagerException(
                        f"Некорректный supplier_code для пользователя {user.login}: {code}, ошибка: {e}"
                    ) from e

        return supplier_codes if supplier_codes else None

    @staticmethod
    async def _generate_data_to_send_on_creation(user: User) -> NewUserScheme:
        """Формирование данных для отправки в 1с при создании пользователей."""
        supplier_codes = await User1CApiManager._generate_supplier_codes(user)
        return NewUserScheme(
            supplier_codes=supplier_codes,
            password=user.hashed_password,
            full_name=user.name,
            email=user.email or user.login,
            group=user.group,
        )

    @staticmethod
    async def _generate_data_to_send_on_update(user: User) -> NewUserFor1CScheme:
        """Формирование данных для отправки в 1с при обновлении ролей."""
        supplier_codes = await User1CApiManager._generate_supplier_codes(user)
        return NewUserFor1CScheme(supplier_codes=supplier_codes, password=user.hashed_password, full_name=user.name)

    @staticmethod
    async def _get_user_by_task(task) -> User:
        user = await engine.find_one(User, User.login == task.data.user_login)
        if not user:
            raise OutdatedTaskException
        return user

    async def create_users_in_1c(self):
        """
        Создать пользователя в 1с
        """
        upload_user_to_1c_tasks = await self._upload_user_tasks_service.get_tasks()
        for task in upload_user_to_1c_tasks:
            try:
                user = await self._get_user_by_task(task)
                new_user = await self._generate_data_to_send_on_creation(user)

                if not new_user.supplier_codes:
                    raise User1CApiManagerException("Отсутствуют поставщики")

                res = await self._client1c.post(f"{self.base_url}user/", new_user.dict(by_alias=True))
                self._error_handler(res)
                await self._set_guid_in_user(res=res, user=user)
                await self._upload_user_tasks_service.delete(task)
            except OutdatedTaskException:
                await self._upload_user_tasks_service.delete(task)
            except User1CApiManagerException as e:
                self.messages_log.error(message=f"{e.txt}", definition="create_users_in_1c")
            except HTTPException as e:
                self.messages_log.error(message=f"{e.detail}", definition="client1c.post")

    async def update_users_in_1c(self):
        """
        Обновить пользователя в 1с
        """
        update_user_in_1c_tasks = await self._update_user_tasks_service.get_tasks()
        for task in update_user_in_1c_tasks:
            try:
                user = await self._get_user_by_task(task)
                new_user = await self._generate_data_to_send_on_update(user)
                res = await self._client1c.put(
                    f"{self.base_url}user/", new_user.dict(by_alias=True), {"guid": user.UUID}
                )
                self._error_handler(res)
                await self._update_user_tasks_service.delete(task)
            except OutdatedTaskException as e:
                # await self._upload_user_tasks_service.delete(task)
                self.messages_log.error(message=f"{e.args}", definition="update_users_in_1c")
            except User1CApiManagerException as e:
                self.messages_log.error(message=f"{e.txt}", definition="update_users_in_1c")
            except HTTPException as e:
                self.messages_log.error(message=f"{e.detail}", definition="client1c.put")

    async def send_access_groups_to_1c_sync(self, user: User, operations: List[AccessGroupOperation]):
        """
        Отправить обновление групп доступа в 1C синхронно
        """
        if not user.UUID:
            raise User1CApiManagerException(f"User {user.login} has no UUID for 1C sync")

        operations_list = []
        for op in operations:
            operation = AccessGroupOperationScheme(type=op.type, access_group=op.access_group)
            operations_list.append(operation)

        user_access_groups_operations = UserAccessGroupsOperations1CScheme(operation=operations_list)

        res = await self._client1c.put(
            f"{self.base_url}user/{user.UUID}/accessGroups",
            user_access_groups_operations.dict(by_alias=True),
        )
        self._error_handler(res)

    async def update_access_group_user_in_1c(self):
        """
        Обновить группы доступа пользователя
        """
        access_groups_in_1c_tasks = await self._update_access_groups_tasks_service.get_tasks()
        for task in access_groups_in_1c_tasks:
            try:
                user = await self._get_user_by_task(task)

                operations = []
                for op in task.data.access_group:
                    operation = AccessGroupOperationScheme(type=op.type, access_group=op.access_group)
                    operations.append(operation)

                user_access_groups_operations = UserAccessGroupsOperations1CScheme(operation=operations)

                res = await self._client1c.put(
                    f"{self.base_url}user/{user.UUID}/accessGroups",
                    user_access_groups_operations.dict(by_alias=True),
                )
                self._error_handler(res)
                await self._update_user_tasks_service.delete(task)
            except OutdatedTaskException as e:
                # await self._upload_user_tasks_service.delete(task)
                self.messages_log.error(message=f"{e.args}", method="update_access_group_user_in_1c")
            except User1CApiManagerException as e:
                self.messages_log.error(message=f"{e.txt}", method="update_access_group_user_in_1c")
            except HTTPException as e:
                self.messages_log.error(message=f"{e.detail}", method="update_access_group_user_in_1c")

    async def start_work_cycle(self):
        """
        Вызов методов для задачи celery
        """
        await self.create_users_in_1c()
        await self.update_users_in_1c()
        await self.update_access_group_user_in_1c()

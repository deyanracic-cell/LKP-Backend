from dataclasses import dataclass
from typing import List, Optional, Union
from odmantic import query
from starlette.exceptions import HTTPException

from core.api.apps.auth.models import User, Role
from core.srv.db.mongodb import engine
from core.srv.func.http_client import AsyncBaseApi
from core.srv.messages_log import MessagesLog
from core.srv.services.client_1c.containers import Client1cContainer
from core.api.apps.user_managers.models import Supplier, AccessGroupOperation
from core.api.apps.user_managers.schemas.responses import NewUserEmailScheme, UserAccessGroupsOperationsScheme, \
    UserAccessGroupsOperations1CScheme, NewUserFor1CScheme, NewUserScheme, AccessGroupOperationScheme
from core.srv.config import LKP_1C_URL

# ToDo Необходимо все роуты заявязать на зависимость от сервиса. В серисе будет клиент 1С
from core.srv.services.tasks.containers import UploadUserTo1CTasksContainer, UpdateUserIn1CTasksContainer, \
    UpdateAccessGroupsIn1CTasksContainer
from core.srv.services.tasks.exceptions import OutdatedTaskException
from core.srv.services.tasks.models import UploadUserTo1CTaskData, UpdateAccessGroupIn1CTaskData
from core.srv.services.tasks.services import TasksService

client1c = Client1cContainer().service()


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
    def user_data(self, user_data: NewUserEmailScheme):
        self._user_data = user_data

    @property
    def users_data(self):
        return self._users_data

    @users_data.setter
    def users_data(self, users_data: List[NewUserEmailScheme]):
        self._users_data = users_data

    def __init__(self, user_data: NewUserEmailScheme = None, users_data: List[NewUserEmailScheme] = None):
        self._user_data = user_data
        self._users_data = users_data

    async def find_user_by_email(self):
        """
        Найти пользователя по почте
        """
        return await engine.find_one(User, query.or_(User.login == self._user_data.email.lower(),
                                                     User.email == self._user_data.email))

    def add_suppliers(self, user):
        """
        Добавление поставщиков пользователю
        """
        sup_ids = [sup.get("supplier_code") for sup in user.suppliers]
        if self._user_data.supplier_codes not in sup_ids:
            user.suppliers.append(
                Supplier(supplier_code=self._user_data.supplier_codes))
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
        """
        Метод для изменения пользователя
        """
        user = await self.find_user_by_email()
        await self.check_missing_user(user)
        user.hashed_password = self._user_data.password
        user.name = self._user_data.full_name
        user = self.add_suppliers(user)

        res = await engine.save(user)
        if res:
            await self._update_user_tasks_service.add(UploadUserTo1CTaskData(user_login=user.login))

        return res

    async def create_users(self):
        """
        Метод для создания пользователей
        """
        users_list = []
        for user_data in self._users_data:
            suppliers = [Supplier(supplier_code=user_data.supplier_codes)] if user_data.supplier_codes else []
            roles = []
            if user_data.roles:
                for role_name in user_data.roles:
                    role = await engine.find_one(Role, Role.name == role_name)
                    if role:
                        roles.append(role.id)

            self._user_data = user_data
            user = await self.find_user_by_email()
            if user:
                # уже существует
                if user.suppliers:
                    raise ValueError("Пользователь с таким email уже существует")

                # обновим поставщиков
                user.suppliers = suppliers
            else:
                # create
                login = user_data.email.lower()

                user = User(
                    login=login,
                    name=user_data.full_name,
                    suppliers=suppliers,
                    hashed_password=user_data.password,
                    email=user_data.email.lower(),
                    phone=user_data.phone,
                    questionnaire_required=user_data.questionnaire_required,
                    roles=roles
                )
            users_list.append(
                user
            )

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
        return await engine.find_one(User, query.or_(User.login == email.lower(),
                                                     User.email == email))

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
            access_groups_data.access_group.append(AccessGroupOperation(type=operation.type,
                                                                        access_group=operation.access_group))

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

    def __init__(self):
        self.async_api_client = AsyncBaseApi()
        self.messages_log = MessagesLog()
        self.base_url = f'{LKP_1C_URL}core/'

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
    def _generate_supplier_codes(user: User) -> Optional[Union[int, List[Union[int, str]]]]:
        supplier_codes = []
        if user.suppliers:
            for sup in user.suppliers:
                code = dict(sup).get("supplier_code") or dict(sup).get("id")
                if code:
                    supplier_codes.append(code)
                else:
                    raise User1CApiManagerException(f'Отсутствует код поставщика для {user.login}: {user.suppliers}')

        return supplier_codes

    @staticmethod
    def _generate_data_to_send_on_creation(user: User) -> NewUserScheme:
        """
        Формирование данных для отправки в 1с при создании пользователей
        """
        supplier_codes = User1CApiManager._generate_supplier_codes(user)
        return NewUserScheme(
            supplier_codes=supplier_codes,
            password=user.hashed_password,
            full_name=user.name,
            email=user.email or user.login)

    @staticmethod
    def _generate_data_to_send_on_update(user: User) -> NewUserFor1CScheme:
        """
        Формирование данных для отправки в 1с при обновлении ролей
        """
        supplier_codes = User1CApiManager._generate_supplier_codes(user)
        return NewUserFor1CScheme(
            supplier_codes=supplier_codes,
            password=user.hashed_password,
            full_name=user.name
        )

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
                new_user = self._generate_data_to_send_on_creation(user)

                if not new_user.supplier_codes:
                    raise User1CApiManagerException("Отсутствуют поставщики")

                res = await client1c.post(f'{self.base_url}user/', new_user.dict(by_alias=True))
                self._error_handler(res)
                await self._set_guid_in_user(res=res, user=user)
                await self._upload_user_tasks_service.delete(task)
            except OutdatedTaskException as e:
                await self._upload_user_tasks_service.delete(task)
            except User1CApiManagerException as e:
                self.messages_log.error(message=f'{e.txt}',
                                        definition='create_users_in_1c')
            except HTTPException as e:
                self.messages_log.error(message=f'{e.detail}',
                                        definition='client1c.post')

    async def update_users_in_1c(self):
        """
        Обновить пользователя в 1с
        """
        update_user_in_1c_tasks = await self._update_user_tasks_service.get_tasks()
        for task in update_user_in_1c_tasks:
            try:
                user = await self._get_user_by_task(task)
                new_user = self._generate_data_to_send_on_update(user)
                res = await client1c.put(f'{self.base_url}user/', new_user.dict(by_alias=True),
                                         {"guid": user.UUID})
                self._error_handler(res)
                await self._update_user_tasks_service.delete(task)
            except OutdatedTaskException as e:
                # await self._upload_user_tasks_service.delete(task)
                self.messages_log.error(message=f'{e.args}',
                                        definition='update_users_in_1c')
            except User1CApiManagerException as e:
                self.messages_log.error(message=f'{e.txt}',
                                        definition='update_users_in_1c')
            except HTTPException as e:
                self.messages_log.error(message=f'{e.detail}',
                                        definition='client1c.put')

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
                    operation = AccessGroupOperationScheme(
                        type=op.type,
                        access_group=op.access_group
                    )
                    operations.append(operation)

                user_access_groups_operations = UserAccessGroupsOperations1CScheme(operation=operations)

                res = await client1c.put(f'{self.base_url}user/{user.UUID}/accessGroups',user_access_groups_operations.dict(by_alias=True))
                self._error_handler(res)
                await self._update_user_tasks_service.delete(task)
            except OutdatedTaskException as e:
                # await self._upload_user_tasks_service.delete(task)
                self.messages_log.error(message=f'{e.args}',
                                        method='update_access_group_user_in_1c')
            except User1CApiManagerException as e:
                self.messages_log.error(message=f'{e.txt}',
                                        method='update_access_group_user_in_1c')
            except HTTPException as e:
                self.messages_log.error(message=f'{e.detail}',
                                        method='update_access_group_user_in_1c')

    async def start_work_cycle(self):
        """
        Вызов методов для задачи celery
        """
        await self.create_users_in_1c()
        await self.update_users_in_1c()
        await self.update_access_group_user_in_1c()

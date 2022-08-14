from dataclasses import dataclass, field
from functools import wraps
from typing import List, Optional, Union
from odmantic import query
from starlette.exceptions import HTTPException
from core.api.apps.auth.models import User
from core.srv.db.mongodb import engine
from core.srv.func.http_client import AsyncBaseApi
from core.srv.messages_log import MessagesLog
from core.srv.services.client_1c.containers import Client1cContainer
from core.api.apps.user_managers.user_fetch_managers import MailUserManager
from core.api.apps.user_managers.models import Supplier, AccessGroup, role_codes, AccessGroupOperation
from core.api.apps.user_managers.schemas.responses import NewUserEmailScheme, AccessGroupScheme, \
    UserAccessGroupsOperationsScheme, \
    AccessGroupOperationScheme, UserAccessGroupsOperations1CScheme, NewUserFor1CScheme, NewUserScheme
from core.srv.config import CREATING_USER_EMAIL, CREATING_USER_PSW_EMAIL, \
    CREATING_USER_IMAP_EMAIL, LKP_1C_URL, CREATING_USER_DELETE_LETTERS

# ToDo Необходимо все роуты заявязать на зависимость от сервиса. В серисе будет клиент 1С
from core.srv.services.tasks.containers import UploadUserTo1CTasksContainer, UpdateUserIn1CTasksContainer
from core.srv.services.tasks.exceptions import OutdatedTaskException
from core.srv.services.tasks.models import UploadUserTo1CTaskData
from core.srv.services.tasks.services import TasksService

client1c = Client1cContainer().service()


def user_save_decorator(func):
    """
    Декоратор для сохранения юзера и присваивания поставщиков
    """

    @wraps(func)
    async def wrapper(self):
        user = await self.find_user_by_email()
        user = func(self, user)
        try:
            user = self.add_suppliers(user)
            await engine.save(user)
        except AttributeError:
            pass

    return wrapper


class UserDBManager:

    def __init__(self, user_data: NewUserEmailScheme = None, users_data: List[NewUserEmailScheme] = None):
        self._user_data = user_data
        self._users_data = users_data
        self.mail_user_handler = MailUserManager(email=CREATING_USER_EMAIL, email_imap=CREATING_USER_IMAP_EMAIL,
                                                 password=CREATING_USER_PSW_EMAIL,
                                                 delete_letters=CREATING_USER_DELETE_LETTERS)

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

    async def find_user_by_email(self):
        """
        Найти пользователя по почте
        """
        return await engine.find_one(User, query.or_(User.login == self.user_data.email.lower(),
                                                     User.email == self.user_data.email))

    def add_suppliers(self, user):
        """
        Добавление поставщиков пользователю
        """
        sup_ids = [sup.get("supplier_code") for sup in user.suppliers]
        if self.user_data.supplier_codes not in sup_ids:
            user.suppliers.append(
                Supplier(supplier_code=self.user_data.supplier_codes))
        return user

    @user_save_decorator
    def create_suppliers_and_user(self, user):
        """
        Создать нового пользователя с поставщиком
        """
        if not user:
            user = User(
                login=self.user_data.email.lower(),
                hashed_password=self.user_data.password,
                name=self.user_data.full_name
            )
        return user

    @user_save_decorator
    def update_user(self, user):
        """
        Изменить пользователя
        """
        try:
            user.hashed_password = self.user_data.password
            user.name = self.user_data.full_name
        except AttributeError:
            pass
        finally:
            return user

    async def select_save_or_change_user(self):
        """
        Метод выбора сохранить или изменить пользователя
        """
        if self.user_data.transaction_type == "Добавление":
            await self.create_suppliers_and_user()
        if self.user_data.transaction_type == "Изменение":
            await self.update_user()

    async def create_or_update_user_or_save_user_role(self):
        """
        Метод сохраняющий или изменяющий пользователя для каждого письма или добавляющий права пользователю
        """
        async for user_data in self.mail_user_handler.get_users_or_role_data():

            if isinstance(user_data, list):
                adding_roles_user_handler = RolesUserManager(roles_schemes=user_data)
                await adding_roles_user_handler.select_add_or_delete_role()
            if isinstance(user_data, NewUserEmailScheme):
                self.user_data = user_data
                await self.select_save_or_change_user()


class UserDBManagerForApi:
    """
    Класс для сохранения пользователей через API
    """
    _upload_user_tasks_service: TasksService = UploadUserTo1CTasksContainer().service()
    _update_user_tasks_service: TasksService = UpdateUserIn1CTasksContainer().service()

    def __init__(self):
        self.user_db_handler = UserDBManager()

    async def find_user_by_email(self):
        return await self.user_db_handler.find_user_by_email()

    def add_suppliers(self, user):
        return self.user_db_handler.add_suppliers(user)

    @staticmethod
    def check_for_user(user):
        """
        Проверка наличия пользователя
        """
        if user:
            raise ValueError("Пользователь с таким email уже существует")

    @staticmethod
    def check_missing_user(user):
        """
        Проверка отсутствия пользователя
        """
        if not user:
            raise ValueError("Пользователя с таким email не существует")

    async def update_user(self):
        """
        Метод для изменения пользователя
        """
        user = await self.find_user_by_email()
        self.check_missing_user(user)
        user.hashed_password = self.user_db_handler.user_data.password
        user.name = self.user_db_handler.user_data.full_name
        user.update_in_1c = True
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
        for user_data in self.user_db_handler.users_data:
            self.user_db_handler.user_data = user_data
            user = await self.user_db_handler.find_user_by_email()
            self.check_for_user(user)

            login = user_data.email.lower()
            users_list.append(
                User(
                    login=login,
                    name=user_data.full_name,
                    suppliers=[Supplier(supplier_code=user_data.supplier_codes)],
                    hashed_password=user_data.password,
                    email=user_data.email
                )
            )

        result = await engine.save_all(users_list)
        if result:
            for user in users_list:
                await self._upload_user_tasks_service.add(UploadUserTo1CTaskData(user_login=user.login))

        return result


@dataclass
class RolesUserManager:
    """
    Класс работы с ролями
    """
    user_data: Optional[UserAccessGroupsOperationsScheme] = None
    user: Optional[User] = None
    roles_schemes: List[AccessGroupScheme] = field(default_factory=list)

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

    async def add_roles_to_user(self, access_group_scheme: Union[AccessGroupScheme, AccessGroupOperationScheme]):
        """
        Метод добавления прав пользователю
        """
        if not self.user:
            self.user = await self.find_user_by_email(access_group_scheme.email)

        access_group = AccessGroup(service=access_group_scheme.access_group,
                                   name=role_codes.get(access_group_scheme.access_group))
        if self.user and (access_group not in self.user.access_groups):
            self.user.access_groups.append(AccessGroup(service=access_group_scheme.access_group,
                                                       name=role_codes.get(access_group_scheme.access_group)))
            # Добавление операций по которым будут создаваться роли у пользователя в 1с
            self.user.access_group_operations.append(AccessGroupOperation(type="add",
                                                                          access_group=access_group_scheme.access_group))
            await engine.save(self.user)

    async def delete_user_roles(self, access_group_scheme: Union[AccessGroupScheme, AccessGroupOperationScheme]):
        """
        Метод удаления прав у пользователя
        """
        if not self.user:
            self.user = await self.find_user_by_email(access_group_scheme.email)

        if self.user:
            self.user.access_groups = [access_groups for access_groups in self.user.access_groups if
                                       access_groups.service != int(access_group_scheme.access_group)]
            # Добавление операций по которым будут удаляться роли у пользователя в 1с
            self.user.access_group_operations.append(
                AccessGroupOperation(type="delete", access_group=access_group_scheme.access_group))
            await engine.save(self.user)

    async def select_add_or_delete_role(self):
        """
       Метод выбора сохранить или удалить права пользователя
        """
        for role_scheme in self.roles_schemes:
            if role_scheme.transaction_type == "Добавление":
                await self.add_roles_to_user(role_scheme)
            if role_scheme.transaction_type == "Удаление":
                await self.delete_user_roles(role_scheme)

    async def update_user_access_groups(self):
        """
        Метод выбора сохранить или удалить права пользователя для API
        """
        self.user = await self.find_user_by_email(self.user_data.email)
        self.check_missing_user(self.user)

        for operation in self.user_data.operations:
            if operation.type == "add":
                await self.add_roles_to_user(operation)
            if operation.type == "delete":
                await self.delete_user_roles(operation)


class User1CApiManagerException(Exception):
    def __init__(self, text):
        self.txt = text


class User1CApiManager:
    """
    Класс для работы с пользователями в 1с
    """
    _upload_user_tasks_service: TasksService = UploadUserTo1CTasksContainer().service()
    _update_user_tasks_service: TasksService = UploadUserTo1CTasksContainer().service()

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
    async def _save_user_to_add_roles(user: User):
        """
        Сохранение юзера, и очищение операций для отправки в 1с
        """
        user.access_group_operations = []
        await engine.save(user)

    @staticmethod
    def _error_handler(res):
        if not isinstance(res, dict):
            raise User1CApiManagerException("Из 1с получены данные неверного типа")
        if res.get("error"):
            raise User1CApiManagerException(res.get("messages"))

    @staticmethod
    def _generate_data_to_send_on_creation(user: User) -> NewUserScheme:
        """
        Формирование данных для отправки в 1с при создании пользователей
        """
        return NewUserScheme(
            supplier_codes=[dict(sup).get("supplier_code") or dict(sup).get("id") for sup in user.suppliers if
                            user.suppliers is not None],
            password=user.hashed_password,
            full_name=user.name,
            email=user.email or user.login)

    @staticmethod
    def _generate_data_to_send_on_update(user: User) -> NewUserFor1CScheme:
        """
        Формирование данных для отправки в 1с при обновлении ролей
        """
        return NewUserFor1CScheme(
            supplier_codes=[dict(sup).get("supplier_code") or dict(sup).get("id") for sup in user.suppliers],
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
                self.messages_log.error(message=f'Error message: {e.txt}',
                                        definition='create_users_in_1c')
            except HTTPException as e:
                self.messages_log.error(message=f'Error message: {e.detail}; url: {self.base_url}',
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
                res = await client1c.put(f'{self.base_url}user/access_groups', new_user.dict(by_alias=True),
                                         {"guid": user.UUID})
                self._error_handler(res)
                await self._update_user_tasks_service.delete(task)
            except User1CApiManagerException as e:
                self.messages_log.error(message=f'Error message: {e.txt}',
                                        definition='update_users_in_1c')
            except HTTPException as e:
                self.messages_log.error(message=f'Error message: {e.detail}; url: {self.base_url}',
                                        definition='client1c.put')

    async def update_access_group_user_in_1c(self):
        """
        Обновить группы доступа пользователя
        """
        for user in await engine.find(User, User.access_group_operations != []):
            try:
                res = await client1c.put(f'{self.base_url}user/{user.UUID}/access_groups',
                                         UserAccessGroupsOperations1CScheme(
                                             operation=user.access_group_operations).dict(by_alias=True))
                self._error_handler(res)
                await self._save_user_to_add_roles(user=user)
            except User1CApiManagerException as e:
                self.messages_log.error(message=f'Error message: {e.txt}',
                                        definition='update_users_in_1c')
            except HTTPException as e:
                self.messages_log.error(message=f'Error message: {e.detail}; url: {self.base_url}',
                                        definition='client1c.put')

    async def start_work_cycle(self):
        """
        Вызов методов для задачи celery
        """
        await self.create_users_in_1c()
        await self.update_users_in_1c()
        await self.update_access_group_user_in_1c()

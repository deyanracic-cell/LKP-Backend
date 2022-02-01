from typing import Any, List, Optional, Union
from odmantic import Field, Model, ObjectId
from starlette.background import BackgroundTasks
from random import randint

from ..user_managers.models import AccessGroup, AccessGroupOperation
from ..srv.security.security import verify_password
from core.srv.api.sms import send_sms
from core.srv.db.mongodb import engine
import phonenumbers
from starlette.exceptions import HTTPException
from core.base.models import Legitimacy


class Permission(Model):
    endpoint: str
    method: str


class Role(Model):
    name: str
    disabled: Optional[bool] = False
    access: List[ObjectId]


class Service(Model):
    name: str = Field(primary_field=True)
    roles: List[ObjectId] = []


class User(Model):
    """
    Модель юзеров
    """
    login: str = Field(primary_field=True)
    phone: Optional[str] = None
    disabled: Optional[bool] = False
    hashed_password: Optional[str] = None
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    roles: Optional[List[ObjectId]] = None
    UUID: Optional[str] = None
    email: Optional[str] = None
    services:  Optional[Union[list, dict, List[Service]]] = None  # Список сервисов из 1с
    suppliers: Optional[list] = []  # Список поставщиков из 1с
    access_groups: Optional[List[AccessGroup]] = []
    access_group_operations: Optional[List[AccessGroupOperation]] = []
    # Операции отправки в 1с для добавления прав пользователя
    current_supplier: Optional[dict] = None  # Текущий поставщик из 1с
    name: Optional[str] = None
    company: Optional[str] = None
    not_use_phone: Optional[bool] = False
    code: Optional[str] = None
    chk_legitimacy: Optional[list] = []  # Список подтвержденных пунктов легитимности
    obj_legitimacy: Optional[list] = None
    need_chk_legitimacy: Optional[bool] = False
    upload_to_1c: Optional[bool] = False
    update_in_1c: Optional[bool] = False

    def check_password(self, password: str):
        return verify_password(password, self.hashed_password)

    async def check_authorization_code(self, code: str):
        if self.code != code:
            # sended_sms = SendedSms(date=datetime.now(), phone=self.phone)
            # await engine.save(sended_sms)
            raise HTTPException(status_code=400, detail="Неверный код или номер телефона")

    async def send_code(self, background_tasks: BackgroundTasks, phone=None):
        code = randint(1000, 9999)
        if phone is None:
            phone = self.phone
        background_tasks.add_task(send_sms, phone, f'Ваш код подтверждения: {code}', code)
        self.code = str(code)
        await engine.save(self)

    async def check_need_chk_legitimacy(self):
        chk_objectid = []
        for i in self.chk_legitimacy:
            chk_objectid.append(ObjectId(i['id']))
        items = await engine.find_one(Legitimacy, {'enabled': True, "_id": {"$nin": chk_objectid}})
        if items:
            self.need_chk_legitimacy = True
        else:
            self.need_chk_legitimacy = False
        await engine.save(self)


class UserInLogin(Model):
    password: str
    login: str

    def add(self):
        self.password


class Post(Model):
    test: Any
    comment: Any


# class UserPhoneConfirm(Model):
#     login: str
#     phone: str
#     code: str


class Phone:
    number = None

    def __init__(self, phone: str):
        self.number = phone

    # async def check_number_input_try(self):
    #     if await engine.count(SendedSms, SendedSms.phone == self.number) >= 3:
    #         raise HTTPException(status_code=400, detail='Превышено число попыток. Пожалуйста, попробуйте через час')

    def is_valid_number(self):
        if not phonenumbers.is_valid_number(phonenumbers.parse(self.number, 'RU')):
            raise HTTPException(status_code=400, detail='Номер не прошел SMS-валидацию')

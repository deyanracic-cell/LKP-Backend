from datetime import datetime
from random import randint
from typing import Any, List, Optional, Union

import phonenumbers
from fastapi import status
from odmantic import Field, Model, ObjectId
from starlette.background import BackgroundTasks
from starlette.exceptions import HTTPException

from core.base.models import Legitimacy
from core.srv.api.sms import send_sms
from core.srv.db.mongodb import engine


class Permission(Model):
    endpoint: str
    method: str


class Role(Model):
    name: str
    disabled: Optional[bool] = False
    access: List[ObjectId]
    excluded: Optional[bool] = False


class Service(Model):
    name: str = Field(primary_field=True)
    roles: Optional[List[ObjectId]] = []
    title: Optional[str] = ""
    code: Optional[str] = ""
    code_1c: Optional[str] = ""
    description: Optional[str] = ""
    partner_view: Optional[bool] = False


class User(Model):
    """
    Модель юзеров
    """

    login: str = Field(primary_field=True)
    phone: Optional[str] = None
    disabled: Optional[bool] = False
    hashed_password: Optional[str] = None
    # access_token: Optional[str] = None
    # refresh_token: Optional[str] = None
    roles: Optional[List[ObjectId]] = []
    UUID: Optional[str] = ""
    email: Optional[str] = None
    services: Optional[Union[list, dict, List[Service]]] = []  # Список сервисов из 1с
    suppliers: Optional[list] = []  # Список поставщиков из 1с (legacy, будет удалено в Этапе 8)
    current_supplier: Optional[dict] = None  # Текущий поставщик из 1с (legacy, будет удалено в Этапе 8)
    customers: Optional[List[ObjectId]] = []  # Нормализованный список ссылок на контрагентов (Customer)
    current_customer: Optional[ObjectId] = None  # Ссылка на текущего выбранного контрагента (Customer)
    name: Optional[str] = None
    company: Optional[str] = None
    not_use_phone: Optional[bool] = False
    code: Optional[str] = None
    chk_legitimacy: Optional[list] = []  # Список подтвержденных пунктов легитимности
    obj_legitimacy: Optional[list] = None
    need_chk_legitimacy: Optional[bool] = False
    # upload_to_1c: Optional[bool] = False
    # update_in_1c: Optional[bool] = False
    questionnaire_required: Optional[bool] = False  # Необходимо заполнить анкету
    inn: Optional[str] = ""
    type: Optional[str] = ""
    group: Optional[str] = ""
    main_user: Optional[bool] = False  # Признак главного пользователя
    created_at: Optional[datetime] = Field(default=None, description="Дата создания УЗ")
    updated_at: Optional[datetime] = Field(default=None, description="Дата обновления УЗ")
    authorized_at: Optional[datetime] = Field(default=None, description="Дата последней авторизации")

    async def check_authorization_code(self, code: str):
        if self.code != code:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Неверный код или номер телефона")

    async def send_code(self, background_tasks: BackgroundTasks, phone=None):
        code = randint(1000, 9999)
        if phone is None:
            phone = self.phone
        background_tasks.add_task(send_sms, phone, f"Ваш код подтверждения для входа в приложение LKP: {code}", code)
        self.code = str(code)
        await engine.save(self)

    async def check_need_chk_legitimacy(self):
        chk_objectid = []
        for i in self.chk_legitimacy:
            chk_objectid.append(ObjectId(i["id"]))
        items = await engine.find_one(Legitimacy, {"enabled": True, "_id": {"$nin": chk_objectid}})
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


class Phone:
    number = None

    def __init__(self, phone: str):
        self.number = phone

    def is_valid_number(self):
        if not phonenumbers.is_valid_number(phonenumbers.parse(self.number, "RU")):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Номер не прошел SMS-валидацию")

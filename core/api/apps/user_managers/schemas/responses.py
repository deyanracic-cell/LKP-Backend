from typing import List, Literal, Optional

from pydantic import Field

from core.api.apps.auth.models import User
from core.api.apps.user_managers.models import AccessGroupOperation
from core.base.schemas.core import BaseModelSchema
from core.base.schemas.odm.core import BaseModelSchemaODM
from core.base.schemas.responses import SuccessResponseData


class NewUserScheme(BaseModelSchemaODM):
    supplier_codes: str | List[str] = Field(description="Код/коды поставщика")
    email: str = Field(description="Электронная почта")
    password: Optional[str] = Field(None, description="Пароль")
    phone: Optional[str] = Field(None, description="Номер телефона")
    full_name: Optional[str] = Field(None, description="Полное имя")
    questionnaire_required: Optional[bool] = Field(False, description="Необходимо заполнить анкету")
    services: Optional[List[str]] = Field(default_factory=list, description="Доступные сервисы")
    main_user: Optional[bool] = Field(None, description="Главный пользователь контрагента")
    inn: Optional[str] = Field(None, description="Номер ИНН")
    type: Optional[str] = Field(None, description="Тип компании", alias="companyType")
    group: Optional[str] = Field(None, description="Группа")


class NewUserFor1CScheme(BaseModelSchemaODM):
    supplier_codes: Optional[List[str]] = Field(None, description="Код/коды поставщика")
    password: str = Field(description="Пароль")
    full_name: Optional[str] = Field(description="Полное имя")


class NewUserEmailScheme(NewUserScheme):
    transaction_type: Optional[str] = Field(None, description="Тип операции")


class UpdateUserScheme(BaseModelSchemaODM):
    """Схема для обновления пользователя - все поля опциональны кроме email"""

    email: str = Field(description="Электронная почта")
    supplier_codes: Optional[str | List[str]] = Field(None, description="Код/коды поставщика")
    password: Optional[str] = Field(None, description="Пароль")
    phone: Optional[str] = Field(None, description="Номер телефона")
    full_name: Optional[str] = Field(None, description="Полное имя")
    questionnaire_required: Optional[bool] = Field(None, description="Необходимо заполнить анкету")
    services: Optional[List[str]] = Field(None, description="Доступные сервисы")
    main_user: Optional[bool] = Field(None, description="Главный пользователь контрагента")
    inn: Optional[str] = Field(None, description="Номер ИНН")
    type: Optional[str] = Field(None, description="Тип компании", alias="companyType")
    group: Optional[str] = Field(None, description="Группа")


class AccessGroupScheme(BaseModelSchemaODM):
    access_group: str = Field(description="Код группы доступа")
    transaction_type: str = Field(description="Операция Добавление/Изменение")
    email: str = Field(description="Электронная почта")


class NewUserSupplierResponseScheme(SuccessResponseData):
    data: List[NewUserScheme]


class UserUpdateResponseSchema(SuccessResponseData):
    data: UpdateUserScheme


class UsersUpdateResponseSchema(SuccessResponseData):
    data: List[UpdateUserScheme]


class UserResponseScheme(SuccessResponseData):
    data: List[User]


class AccessGroupOperationScheme(BaseModelSchemaODM):
    id: Optional[str] = Field(None, description="ID операции (опционально)")
    type: Literal["add", "delete"] = Field(description="Тип операции add/delete")
    access_group: str = Field(description="Код группы доступа", alias="accessGroup")

    class Meta:
        odm_class = AccessGroupOperation


class UserAccessGroupsOperationsScheme(BaseModelSchemaODM):
    id: Optional[str] = Field(None, description="ID пользователя (опционально)")
    email: str
    operations: List[AccessGroupOperationScheme]


class UserAccessGroupsOperations1CScheme(BaseModelSchemaODM):
    operation: List[AccessGroupOperationScheme]


class UpdateAccessGroupsRequestScheme(BaseModelSchema):
    """Схема запроса для endpoint update_access_groups - принимает массив операций"""

    data: List[UserAccessGroupsOperationsScheme]


class UserAccessGroupsOperationsResponseScheme(SuccessResponseData):
    data: List[UserAccessGroupsOperationsScheme]


class UserCheckDataScheme(BaseModelSchemaODM):
    """Данные пользователя для check_users"""

    user: str = Field(description="Полное имя")
    id: str = Field(description="UUID")
    inn: str = Field(description="ИНН")
    name: str = Field(description="Компания")
    firstname: Optional[str] = Field(None, description="Имя")
    surname: Optional[str] = Field(None, description="Фамилия")
    patronymic: Optional[str] = Field(None, description="Отчество")
    phone: Optional[str] = Field(None, description="Телефон")
    email: str = Field(description="Email")
    main_user: bool = Field(description="Главный пользователь")
    authorized_at: Optional[str] = Field(None, description="Дата авторизации")
    roles: List[str] = Field(default_factory=list, description="Роли")
    services: List[str] = Field(default_factory=list, description="Доступные сервисы")
    currentUser: bool = Field(default=False, description="Текущий авторизованный пользователь")


class CheckUsersResponseScheme(SuccessResponseData):
    """Ответ check_users"""

    data: List[UserCheckDataScheme]

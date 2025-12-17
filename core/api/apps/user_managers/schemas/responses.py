from typing import List, Optional, Union

from pydantic import Field

from core.api.apps.auth.models import User
from core.api.apps.user_managers.models import AccessGroupOperation
from core.base.schemas.odm.core import BaseModelSchemaODM
from core.base.schemas.responses import SuccessResponseData


class NewUserScheme(BaseModelSchemaODM):
    supplier_codes: Union[int, List[Union[int, str]]] = Field(description="Код/коды поставщика")
    email: str = Field(description="Электронная почта")
    password: Optional[str] = Field(None, description="Пароль")
    phone: Optional[str] = Field(None, description="Номер телефона")
    full_name: Optional[str] = Field(None, description="Полное имя")
    questionnaire_required: Optional[bool] = Field(False, description="Необходимо заполнить анкету")
    roles: Optional[List[str]] = []
    inn: Optional[str] = Field(None, description="Номер ИНН")
    type: Optional[str] = Field(None, description="Тип компании", alias="companyType")
    group: Optional[str] = Field(None, description="Группа")


class NewUserFor1CScheme(BaseModelSchemaODM):
    supplier_codes: Optional[Union[int, List[Union[int, str]]]] = Field(description="Код/коды поставщика")
    password: str = Field(description="Пароль")
    full_name: Optional[str] = Field(description="Полное имя")


class NewUserEmailScheme(NewUserScheme):
    transaction_type: Optional[str] = Field(None, description="Тип операции")


class AccessGroupScheme(BaseModelSchemaODM):
    access_group: str = Field(escription="Код группы доступа")
    transaction_type: str = Field(escription="Операция Добавление/Изменение")
    email: str = Field(escription="Электронная почта")


class NewUserSupplierResponseScheme(SuccessResponseData):
    data: List[NewUserScheme]


class UserUpdateResponseSchema(SuccessResponseData):
    data: NewUserScheme


class UserResponseScheme(SuccessResponseData):
    data: List[User]


class AccessGroupOperationScheme(BaseModelSchemaODM):
    type: str = Field(escription="Тип операции add/delete")
    access_group: str = Field(escription="Код группы доступа")

    class Meta:
        odm_class = AccessGroupOperation


class UserAccessGroupsOperationsScheme(BaseModelSchemaODM):
    email: str
    operations: List[AccessGroupOperationScheme]


class UserAccessGroupsOperations1CScheme(BaseModelSchemaODM):
    operation: List[AccessGroupOperationScheme]


class UserAccessGroupsOperationsResponseScheme(SuccessResponseData):
    data: UserAccessGroupsOperationsScheme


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


class CheckUsersResponseScheme(SuccessResponseData):
    """Ответ check_users"""

    data: List[UserCheckDataScheme]


class UpdateAccessPermissionResponseScheme(SuccessResponseData):
    """Ответ update_access_permission"""

    data: List[UserCheckDataScheme]

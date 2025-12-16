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
    """Schema for user check response data"""

    user: str = Field(description="Full user name")
    id: str = Field(description="User UUID")
    inn: str = Field(description="User INN")
    name: str = Field(description="Company name")
    firstname: Optional[str] = Field(None, description="First name")
    surname: Optional[str] = Field(None, description="Surname")
    patronymic: Optional[str] = Field(None, description="Patronymic")
    phone: Optional[str] = Field(None, description="Phone number")
    email: str = Field(description="Email address")
    main_user: bool = Field(description="Main user flag")
    authorization_date: Optional[str] = Field(None, description="Authorization date")


class CheckUsersResponseScheme(SuccessResponseData):
    """Response schema for check_users endpoint"""

    data: List[UserCheckDataScheme]

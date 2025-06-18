from enum import Enum
from typing import Optional, Union

from pydantic import BaseModel, Field


class Gender(str, Enum):
    male = "Мужской"
    female = "Женский"


class DayOfWeeks(str, Enum):
    monday = "Пн"
    tuesday = "Вт"
    wednesday = "Ср"
    thursday = "Чт"
    friday = "Пт"
    saturday = "Сб"
    sunday = "Вс"


"""
Эти модельки, которые начинаются с нижнего подчеркивания являются `BaseModel`, чтобы можно было
производить множественное наследование и не было из-за этого проблем

Эти приватные классы должны содержать только структуру данных
без бизнес-логики и не использоваться в конечных классах напрямую

Если необходимо использовать именно структуру данных без бизнес логики (в роутах, в обработчиках), то необходимо создать
отдельных класс наследник от изначального класса без нижнего подчеркивания

К примеру:
```
class _ProfileData(BaseModel):
    id: Optional[str]
    name: Optional[str]
    gender: Optional[Gender]
    birthdate: Optional[datetime.date]
    email: Optional[EmailStr]

class ProfileData(_ProfileData):
    pass

```

<<<ВНИМАНИЕ>>>
В моделях-примесях НЕЛЬЗЯ определять класс `Config`, т.к. иначе будет возникать
проблема разрешения при множественном наследовании.

P.S.:
Если модель-примесь примешивается в класс, который наследуется от `BaseModelSchema`, то автоматическая генерация алиасов
в camelCase будет работать, но тогда IDE не может переварить такую магию и ругается на отсутствующие атрибуты.
Хоть проект и будет при этом запускаться и работать.
"""


class _ProfileData(BaseModel):
    """
    Схема профиля.

    <!---
    Т.к. зависит от модели `User`, у которой все поля являются не обязательными,
    то и тут все поля тоже не обязательные
    -->
    """

    login: Optional[str]
    uuid: Optional[str]
    access_token: Optional[str]
    email: Optional[str]
    name: Optional[str]
    roles: Union[list, dict, None]  # services
    suppliers: Optional[list]
    current_supplier: Optional[dict]
    phone: Optional[str]
    not_use_phone: Optional[bool]
    obj_legitimacy: Optional[list]
    need_chk_legitimacy: Optional[bool]
    questionnaire_required: Optional[bool] = False
    questionnaire_can_edit: Optional[bool] = False
    lkp_1c_url: Optional[str] = None
    inn: Optional[str]
    company_type: Optional[str]


class _TokenData(BaseModel):
    access_token: Optional[str] = Field(None)
    refresh_token: Optional[str] = Field(None)
    expires_in: Optional[float] = Field(None, description="время с начала времен в миллисекундах + время жизни токена")

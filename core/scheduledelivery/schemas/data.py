import datetime
from typing import List, Optional

from odmantic.bson import ObjectId

from core.auth.models import User
from core.base.models import UserSendedSmsResult
from core.base.schemas.base import _TokenData, _ProfileData
from core.base.schemas.core import BaseModelSchema
from core.base.schemas.odm.core import BaseModelSchemaODM
from core.srv.config import ACCESS_TOKEN_EXPIRE_MINUTES


class CommonData(BaseModelSchemaODM):
    id: Optional[str]
    name: Optional[str]


class CitiesData(BaseModelSchemaODM):
    id: Optional[str]
    name: Optional[str]


class ShopsData(BaseModelSchemaODM):
    id: Optional[str]
    name: Optional[str]
    city: Optional[str]


class FormatsData(BaseModelSchemaODM):
    id: Optional[str]
    name: Optional[str]
    code: Optional[str]


class FormatsShopsData(BaseModelSchemaODM):
    formats: List[FormatsData]
    shops: List[CitiesData]


class WaresGroupData(BaseModelSchemaODM):
    name: Optional[str]


class ScheduleDeliveryData(BaseModelSchemaODM):
    shop: Optional[str]
    format: Optional[str]
    date: Optional[str]
    dayofweek: Optional[str]
    waresgroups: List[WaresGroupData]


class ScheduleDeliveryConditionData(BaseModelSchemaODM):
    format_list: List[FormatsData]
    city_list: List[CitiesData]
    shop_list: List[WaresGroupData]
    date: Optional[str]
    day_of_week: Optional[str]
    wares_groups: List[WaresGroupData]
    producer: List[CommonData]
    periodicity: Optional[str]  # периодичность поставки
    weekends_order: Optional[list]  # выходные дни для заказа
    time_order: Optional[str]  # время заказа до
    sending: Optional[str]  # способ отправки
    time_delivery: Optional[str]  # срок поставки, дн
    day_delivery: Optional[list]  # дни поставки
    weekends_delivery: Optional[list]  # выходные дни для отгрузки

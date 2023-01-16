from typing import Optional, List
from pydantic import Field
from core.base.schemas.core import BaseModelSchema
from core.base.schemas.loymax.types import DateTimeUTC


class BoughtHistoryItemData(BaseModelSchema):
    """No description"""

    receipt_id: Optional[str] = Field(
        None, description='Идентификатор покупки во внешних системах.'
    )
    check_number: Optional[int] = Field(None, description="Номер чека")
    date: Optional[DateTimeUTC] = Field(None, description='Дата/время события.')
    summ: Optional[float] = Field(None, description='Сумма.')
    logo: Optional[str]
    bonuses: Optional[float] = Field(None, description='Сумма.')
    history_discount: Optional[float]
    address: Optional[str] = Field(None, description='Описание.')
    shop_id: Optional[str] = Field(None, description="Идентификатор магазина")

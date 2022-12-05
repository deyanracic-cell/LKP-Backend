from typing import List, Optional

from pydantic import BaseModel, Field


class PromoProposalApproval(BaseModel):
    id: str = Field(description="УИД заявки", alias="id")


class Cities(BaseModel):
    id: str = Field(description="УИД города", alias="id")


class ItemsPromo(BaseModel):
    id: str = Field(description="идентификатор номенклатуры (поддерживается название, штрихкод, код номенклатуры)",
                    alias="id")
    count: str = Field(description="количество", alias="count")
    price: str = Field(description="цена в промоакции на период промоакции", alias="price")
    price_purchase: Optional[str] = Field(description="цена закупки на период промоакции (необязательное поле)",
                                          alias="pricePurchase")


class PromoProposalCreate(BaseModel):
    supplier_code: str = Field(description="код контрагента", alias="supplierCode")
    period_start: str = Field(description="начало периода промо", alias="periodStart")
    period_end: str = Field(description="конец периода промо", alias="periodEnd")
    purchase_start: str = Field(description="начало периода закупа", alias="purchaseStart")
    purchase_end: str = Field(description="конец периода закупа", alias="purchaseEnd")
    cell_id: str = Field(description="УИД ячейки промо", alias="cellID")
    cities: List[Cities] = Field(description="массив городов", alias="cities")
    items: List[ItemsPromo] = Field(description="массив описания номенклатуры заявки", alias="items")


class PromoProposalChange(BaseModel):
    id: str = Field(description="УИД заявки", alias="id")
    supplier_code: str = Field(description="код контрагента", alias="supplierCode")
    period_start: str = Field(description="начало периода промо", alias="periodStart")
    period_end: str = Field(description="конец периода промо", alias="periodEnd")
    purchase_start: str = Field(description="начало периода закупа", alias="purchaseStart")
    purchase_end: str = Field(description="конец периода закупа", alias="purchaseEnd")
    cell_id: str = Field(description="УИД ячейки промо", alias="cellID")
    cities: List[Cities] = Field(description="массив городов", alias="cities")
    items: List[ItemsPromo] = Field(description="массив описания номенклатуры заявки", alias="items")

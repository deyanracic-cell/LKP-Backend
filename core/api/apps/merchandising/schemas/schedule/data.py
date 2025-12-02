from typing import List, Optional, Union

from pydantic import BaseModel, Field


class ProductGroupData(BaseModel):
    product_group: Union[str, int, None] = Field(default=None, alias="productGroup")
    name: Optional[str] = Field(default=None)
    guids: Optional[List[str]] = Field(default=None)


class ScheduleData(BaseModel):
    day_number: int = Field(alias="dayNumber")
    start: str = Field()
    end: str = Field()


class ResponsibleData(BaseModel):
    name: Optional[str] = Field(default=None)
    phone: Optional[str] = Field(default=None)
    email: Optional[str] = Field(default=None)


class WorkingHoursData(BaseModel):
    guid: Optional[str] = Field(default=None)
    merchandiser: Optional[str] = Field(default=None)
    merchandiser_name: Optional[str] = Field(default=None, alias="merchandiserName")
    store: Optional[str] = Field(default=None)
    storeName: Optional[str] = Field(default=None)
    schedule: Optional[List[ScheduleData]] = Field(default=None, alias="schedule")
    responsible: Optional[ResponsibleData] = Field(default=None)
    store_address: Optional[str] = Field(default=None, alias="storeAddress")


class MerchandisersScheduleData(BaseModel):
    guid: Optional[str] = Field(default=None)
    status: Optional[str] = Field(default=None)
    comment: Optional[str] = Field(default=None)
    period: Optional[str] = Field(default=None)
    working_hours: Optional[List[WorkingHoursData]] = Field(default=None, alias="workingHours")
    product_groups: Optional[List[ProductGroupData]] = Field(default=None, alias="productGroups")
    supplier_id: Optional[str] = Field(None, description="Код контрагента", alias="supplierId")
    fill_with_all_merchandisers: Optional[bool] = Field(default=False, alias="fillWithAllMerchandisers")
    number: Optional[str] = Field(default=None)
    performance: Optional[str] = Field(default=None)
    date: Optional[str] = Field(default=None)
    responsible: Optional[str] = Field(default=None)


class MerchandisersScheduleShortData(BaseModel):
    guid: Optional[str] = Field()
    period: Optional[str] = Field()
    status: Optional[str] = Field()
    comment: Optional[str] = Field()
    number: Optional[str] = Field()
    performance: Optional[str] = Field()
    date: Optional[str] = Field()
    responsible: Optional[str] = Field()


class TemplateWorkScheduleItem(BaseModel):
    start: str
    end: str


class TemplateWorkScheduleCreateItem(BaseModel):
    workSchedule: List[TemplateWorkScheduleItem]
    guid: str


class TemplateWorkScheduleRegisterItem(BaseModel):
    data: str


class TemplateCreate(BaseModel):
    supplier_id: str = Field(None, description="Код контрагента", alias="supplierId")
    name: str
    fillingMethod: str  # "ПоНеделям" или "ПоЦикламПроизвольнойДлины"
    workSchedule: List[TemplateWorkScheduleItem]


class TemplateUpdate(BaseModel):
    supplier_id: str = Field(None, description="Код контрагента", alias="supplierId")
    name: Optional[str] = None
    fillingMethod: Optional[str] = None
    workSchedule: Optional[List[TemplateWorkScheduleItem]] = None
    delete_mark: Optional[bool] = Field(False, alias="deleteMark")
    guid: Optional[str] = None


class TemplateResponse(BaseModel):
    guid: str
    code: str
    name: str
    fillingMethod: str


class TemplateFullInfoData(BaseModel):
    guid: str
    code: str
    name: str
    fillingMethod: str
    workSchedule: List[TemplateWorkScheduleItem]


class TemplateRegister(BaseModel):
    supplier_id: str = Field(None, description="Код контрагента", alias="supplierId")

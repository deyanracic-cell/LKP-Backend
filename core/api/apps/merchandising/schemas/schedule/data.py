import datetime

from pydantic import BaseModel, Field
from typing import List, Optional

class ProductGroupData(BaseModel):
    product_group: Optional[str] = Field(default= None,alias="productGroup")
    name: Optional[str] = Field(default= None)
    guids: Optional[List[str]] = Field(default= None)

class ScheduleData(BaseModel):
    day_number: int = Field(alias="dayNumber")
    start: str = Field()
    end: str = Field()

class WorkingHoursData(BaseModel):
    guid: Optional[str] = Field(default= None)
    merchandiser: Optional[str] = Field(default= None)
    merchandiser_name: Optional[str ]= Field(default= None, alias="merchandiserName")
    store: Optional[str] = Field(default= None)
    storeName: Optional[str] = Field(default= None)
    schedule: Optional[List[ScheduleData]] = Field(default= None, alias="schedule")

class MerchandisersScheduleData(BaseModel):
    guid: Optional[str] = Field(default= None)
    status: Optional[str] = Field(default= None)
    comment: Optional[str] = Field(default= None)
    period: Optional[str] = Field(default= None)
    working_hours: Optional[List[WorkingHoursData]] = Field(default= None,alias="workingHours")
    product_groups: Optional[List[ProductGroupData] ]= Field(default= None,alias="productGroups")
    supplier_id: Optional[str] = Field(None, description="Код контрагента", alias="supplierId")
    store: Optional[str] = Field(deafult= None)

class MerchandisersScheduleShortData(BaseModel):
    guid: str = Field()
    period: str = Field()
    status: str = Field()
    comment: str = Field()
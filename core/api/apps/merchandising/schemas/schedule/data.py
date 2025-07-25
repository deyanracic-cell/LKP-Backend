import datetime

from pydantic import BaseModel, Field
from typing import List, Optional

class ProductGroupData(BaseModel):
    product_group: str = Field(alias="productGroup")
    name: str = Field()
    guids: List[str] = Field()

class ScheduleData(BaseModel):
    day_number: int = Field(alias="dayNumber")
    start: datetime.time = Field()
    end: datetime.time = Field()

class WorkingHoursData(BaseModel):
    guid: str = Field()
    merchandiser: str = Field()
    merchandiser_name: str = Field(alias="merchandiserName")
    store: str = Field()
    storeName: str = Field()
    schedule: List[ScheduleData] = Field(alias="schedule")

class MerchandisersScheduleData(BaseModel):
    guid: str = Field()
    status: str = Field()
    comment: str = Field()
    working_hours: List[WorkingHoursData] = Field(alias="workingHours")
    product_groups: List[ProductGroupData] = Field(alias="productGroups")

class MerchandisersScheduleShortData(BaseModel):
    guid: str = Field()
    period: datetime.time = Field()
    status: str = Field()
    comment: str = Field()
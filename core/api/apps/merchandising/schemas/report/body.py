from typing import List, Optional

from pydantic import BaseModel, Field



class ProductivityDateData(BaseModel):
    date: str = Field(description="Дата в формате ISO")
    numberOfSKU: float = Field(description="Кол-во SKU")
    SKUPerHour: float = Field(description="SKU в час")
    timePlan: Optional[str] = Field(None, description="Время план в формате ISO (только время)")
    timeFact: Optional[str] = Field(None, description="Время факт в формате ISO (только время)")
    discrepancy: Optional[str] = Field(None, description="Расхождение в формате ISO (только время)")


class ProductivityMonthData(BaseModel):
    monthsName: str = Field(description="Имя месяца")
    dates: List[ProductivityDateData] = Field(description="Данные по дням")


class ProductivityStoreData(BaseModel):
    store: str = Field(description="GUID магазина")
    storeName: str = Field(description="Представление магазина")
    months: List[ProductivityMonthData] = Field(description="Данные по месяцам")


class ProductivityUnitData(BaseModel):
    unitName: str = Field(description="Единица измерения")
    stores: List[ProductivityStoreData] = Field(description="Данные по магазинам")


class ProductivityMerchandiserData(BaseModel):
    merchandiser: str = Field(description="GUID мерчендайзера")
    merchandiserName: str = Field(description="Представление мерчендайзера")
    unitsOfMeasurement: List[ProductivityUnitData] = Field(description="Данные по единицам измерения")


class ProductivityReportItem(BaseModel):
    typeOfOperation: str = Field(description="Вид операции")
    merchandisers: List[ProductivityMerchandiserData] = Field(description="Данные по мерчендайзерам")


class ScheduleDayData(BaseModel):
    dayNumber: int = Field(description="Номер дня")
    start: Optional[str] = Field(None, description="Время начала")
    end: Optional[str] = Field(None, description="Время окончания")


class ScheduleReportItem(BaseModel):
    merchandiser: str = Field(description="GUID мерчендайзера")
    merchandiserName: str = Field(description="Представление мерчендайзера")
    store: str = Field(description="GUID магазина")
    storeName: str = Field(description="Представление магазина")
    responsible: str = Field(description="Представление ответственного")
    schedule: List[ScheduleDayData] = Field(description="График работы")
    totalNumberOfHours: float = Field(description="Общее время работы")
    productGroups: str = Field(description="Представление группы товаров")
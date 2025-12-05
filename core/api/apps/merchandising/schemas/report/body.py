from typing import List, Optional

from pydantic import BaseModel, Field


class DataItem(BaseModel):
    typeOfOperation: str = Field(..., description="Внутренний идентификатор вида операции")
    merchandiser: str = Field(..., description="GUID мерчандайзера")
    merchandiserName: str = Field(..., description="Имя мерчандайзера")
    unit: str = Field(..., description="Единица измерения")
    month: str = Field(..., description="Дата в ISO формате (месяц)")
    date: str = Field(..., description="Дата в ISO формате")
    quantity: float = Field(..., description="Количество")
    skuPerHour: float = Field(..., description="SKU в час")
    secondsPlan: float = Field(..., description="Секунды план")
    secondsFact: float = Field(..., description="Секунды факт")
    secondsDivergence: float = Field(..., description="Расхождение в секундах")


class StoreData(BaseModel):
    store: str = Field(..., description="Код магазина")
    storeName: str = Field(..., description="Название магазина")
    data: List[DataItem] = Field(..., description="Массив с детальной информацией")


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


class DeactivationReportItem(BaseModel):
    merchandiser: str = Field(description="GUID мерчендайзера")
    merchandiserName: str = Field(description="Представление мерчендайзера")
    period: str = Field(description="Период отчета")
    reasonForDeactivation: str = Field(description="Причина деактивации")
    comment: str = Field(description="Комментарий")
    userName: str = Field()

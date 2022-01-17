from pydantic import BaseModel, Field


class SupplierBody(BaseModel):
    id: str = Field(..., description="ID поставщика")


class ScheduleDeliveryBody(BaseModel):
    id: str = Field(..., description="ID поставщика")
    date_from: str = Field(..., description="Дата начала поиска")
    date_to: str = Field(..., description="Дата окончания поиска")
    formats_shops: str = Field(description="Форматы магазинов")
    shops: str = Field(description="Список магазинов")

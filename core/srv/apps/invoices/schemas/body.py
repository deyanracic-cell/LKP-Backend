from typing import Optional, List
from pydantic import BaseModel, Field
import datetime


class InvoicesRegisterItem(BaseModel):
    invoice_id: str = Field(description="Идентификатор накладной", alias="invoiceId")


class InvoicesRegisterAddBody(BaseModel):
    id: str = Field(description="Идентификатор реестра")
    date: Optional[datetime.date] = Field(description="Дата реестра")
    items: Optional[List[InvoicesRegisterItem]]


class InvoicesRegisterSendBody(BaseModel):
    register_id: str = Field(description="ID реестра", alias="registerId")


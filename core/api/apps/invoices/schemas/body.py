from typing import Optional, List
from pydantic import BaseModel, Field
import datetime


class InvoicesRegisterItem(BaseModel):
    invoice_id: str = Field(description="Идентификатор накладной", alias="invoiceId")


class InvoicesRegisterAddBody(BaseModel):
    supplier_id: str = Field(description="Код поставщика", alias="supplierId")
    items: Optional[List[InvoicesRegisterItem]]


class InvoicesRegisterEditBody(BaseModel):
    items: Optional[List[InvoicesRegisterItem]]


class InvoicesRegisterSendBody(BaseModel):
    register_id: str = Field(description="ID реестра", alias="registerId")


class DocumentsCheckBody(BaseModel):
    invoices: List[str] = Field(description="ID ПН через запятую")


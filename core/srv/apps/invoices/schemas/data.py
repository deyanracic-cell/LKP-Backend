import datetime
from typing import List, Optional
from pydantic import Field
from core.base.schemas.odm.core import BaseModelSchemaODM


class InvoiceItem(BaseModelSchemaODM):
    line: Optional[int] = Field(description="Номер строки")
    product_name: Optional[str] = Field(description="Наименование товара")
    amount: Optional[float] = Field(description="Количество товара")
    unit: Optional[str] = Field(description="Наименование единицы")


class InvoiceData(BaseModelSchemaODM):
    id: str = Field(description="Идентификатор накладной")
    number: Optional[str] = Field(description="Номер накладной")
    date: Optional[datetime.date] = Field(description="Дата накладной")
    sum: Optional[float] = Field(description="Сумма накладной")
    vat_amount: Optional[float] = Field(description="Сумма НДС")
    supplier_invoice_number: Optional[str] = Field(description="Номер ТТН поставщика")
    supplier_invoice_date: Optional[datetime.date] = Field(description="Дата ТТН поставщика")
    supplier_invoice_sum: Optional[float] = Field(description="Сумма ТТН поставщика")
    firm: Optional[str] = Field(description="Организация")
    shop: Optional[str] = Field(description="Магазин")
    errors: Optional[str] = Field(description="Категории ошибок")
    status: Optional[str] = Field(description="Статус")
    items: Optional[List[InvoiceItem]] = Field(description="Табличная часть")


class InvoicesRegisterItemData(BaseModelSchemaODM):
    invoice_id: str = Field(description="Идентификатор накладной")
    number: Optional[str] = Field(description="Номер накладной")
    supplier_invoice_number: Optional[str] = Field(description="Номер ТТН поставщика")


class InvoicesRegisterData(BaseModelSchemaODM):
    id: str = Field(description="Идентификатор реестра")
    number: Optional[str] = Field(description="Номер реестра")
    date: Optional[datetime.date] = Field(description="Дата реестра")
    status: Optional[str] = Field(description="Статус реестра")
    completed: Optional[int] = Field(description="Отработано накладных в реестре")
    errors: Optional[str] = Field(description="В накладных реестра имеются ошибки")
    items: Optional[List[InvoicesRegisterItemData]]


class InvoicesRegisterStatusData(BaseModelSchemaODM):
    id: str = Field(description="Идентификатор реестра")
    status: Optional[str] = Field(description="Статус реестра")

import datetime
from typing import List, Optional
from pydantic import Field
from core.base.data import ObjectData
from core.base.schemas.odm.core import BaseModelSchemaODM


class InvoicesFiltersData(BaseModelSchemaODM):
    firms: Optional[List[ObjectData]] = Field(description="Список организаций")
    cities: Optional[List[ObjectData]] = Field(description="Список городов")
    stores: Optional[List[ObjectData]] = Field(description="Список магазинов")
    store_formats: Optional[List[ObjectData]] = Field(description="Список направлений торговой сети")
    storages: Optional[List[ObjectData]] = Field(description="Список складов")
    errors: Optional[List[ObjectData]] = Field(description="Список категорий ошибок")
    statuses: Optional[List[ObjectData]] = Field(description="Список статусов")


class InvoiceItem(BaseModelSchemaODM):
    line: Optional[int] = Field(description="Номер строки")
    product_name: Optional[str] = Field(description="Наименование товара")
    amount: Optional[float] = Field(description="Количество товара")
    unit: Optional[str] = Field(description="Наименование единицы")
    price: Optional[str] = Field(description="Цена товара")


class InvoiceHeader(BaseModelSchemaODM):
    id: str = Field(description="Идентификатор накладной")
    number: Optional[str] = Field(description="Номер накладной")
    date: Optional[datetime.datetime] = Field(description="Дата накладной")
    sum: Optional[float] = Field(description="Сумма накладной")
    vat_amount: Optional[float] = Field(description="Сумма НДС")
    supplier_invoice_number: Optional[str] = Field(description="Номер ТТН поставщика")
    supplier_invoice_date: Optional[datetime.datetime] = Field(description="Дата ТТН поставщика")
    supplier_invoice_sum: Optional[float] = Field(description="Сумма ТТН поставщика")
    supplier_invoice_vat_amount: Optional[float] = Field(description="Сумма НДС поставщика")
    firm: Optional[str] = Field(description="Организация")
    city: Optional[str] = Field(description="Город")
    store: Optional[str] = Field(description="Магазин")
    store_format: Optional[str] = Field(description="Направление торговой сети")
    storage: Optional[str] = Field(description="Склад")
    errors: Optional[str] = Field(description="Категории ошибок")
    payment_suspended: Optional[bool] = Field(description="Платеж по документу приостановлен")
    status: Optional[str] = Field(description="Статус")
    payment_orders: Optional[str] = Field(description="Номера платежных поручений")
    payer: Optional[str] = Field(description="Плательщик")


class InvoiceItems(BaseModelSchemaODM):
    items: Optional[List[InvoiceItem]] = Field(description="Табличная часть")


class InvoiceData(InvoiceItems, InvoiceHeader):
    pass


class InvoicesData(BaseModelSchemaODM):
    total_count: int = Field(description="Общее количество ТТН")
    invoices: Optional[List[InvoiceHeader]] = Field(description="Список ТТН")


class InvoicesRegisterHeader(BaseModelSchemaODM):
    id: str = Field(description="Идентификатор реестра")
    number: Optional[str] = Field(description="Номер реестра")
    date: Optional[datetime.datetime] = Field(description="Дата реестра")
    status: Optional[str] = Field(description="Статус реестра")
    number_documents: Optional[int] = Field(description="Количество документов в реестре")
    completed: Optional[int] = Field(description="Отработано накладных в реестре")
    date_start: Optional[datetime.datetime] = Field(description="Дата начала работы с реестром")
    errors: Optional[bool] = Field(description="В накладных реестра имеются ошибки")
    editable: Optional[bool] = Field(description="Доступность реестра для редактирования")


class InvoicesRegisterItem(BaseModelSchemaODM):
    invoice_id: str = Field(description="Идентификатор накладной")
    invoice_number: Optional[str] = Field(description="Номер накладной")
    invoice_date: Optional[datetime.datetime] = Field(description="Дата накладной")
    supplier_invoice_number: Optional[str] = Field(description="Номер ТТН поставщика")
    errors: Optional[bool] = Field(description="В накладной реестра имеются ошибки")


class RegisterItems(BaseModelSchemaODM):
    items: Optional[List[InvoicesRegisterItem]] = Field(description="Табличная часть")


class InvoicesRegisterData(RegisterItems, InvoicesRegisterHeader):
    pass


class InvoicesStatisticData(BaseModelSchemaODM):
    reporting_date: Optional[datetime.datetime] = Field(description="Дата начала статистики")
    sent: Optional[int] = Field(description="Количество отправленных поставщиком реестров")
    accepted: Optional[int] = Field(description="Количество принятых бухгалтером реестров")
    completed: Optional[int] = Field(description="Отработано накладных в реестрах")
    number_documents: Optional[int] = Field(description="Количество документов в реестрах")


class InvoicesRegisterStatusData(BaseModelSchemaODM):
    id: str = Field(description="Идентификатор реестра")
    status: Optional[str] = Field(description="Статус реестра")

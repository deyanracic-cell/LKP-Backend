import datetime
from typing import List, Optional, Union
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
    product_name: Optional[str] = Field(description="Наименование товара", alias="productName")
    amount: Optional[float] = Field(description="Количество товара")
    sum: Optional[float] = Field(description="Сумма")
    unit: Optional[str] = Field(description="Наименование единицы")
    price: Optional[float] = Field(description="Цена товара")


class InvoiceHeader(BaseModelSchemaODM):
    id: str = Field(description="Идентификатор накладной")
    number: Optional[str] = Field(description="Номер накладной")
    date: Optional[datetime.datetime] = Field(description="Дата накладной")
    sum: Optional[float] = Field(description="Сумма накладной")
    vat_amount: Optional[float] = Field(description="Сумма НДС", alias="vatAmount")
    supplier_invoice_number: Optional[str] = Field(description="Номер ТТН поставщика", alias="supplierInvoiceNumber")
    supplier_invoice_date: Optional[datetime.datetime] = Field(description="Дата ТТН поставщика",
                                                               alias="supplierInvoiceDate")
    supplier_invoice_sum: Optional[float] = Field(description="Сумма ТТН поставщика", alias="supplierInvoiceSum")
    supplier_invoice_vat_amount: Optional[float] = Field(description="Сумма НДС поставщика",
                                                         alias="supplierInvoiceVatAmount")
    firm: Optional[str] = Field(None, description="Организация")
    city: Optional[str] = Field(None, description="Город")
    store: Optional[str] = Field(None, description="Магазин")
    store_format: Optional[str] = Field(None, description="Направление торговой сети", alias="storeFormat")
    storage: Optional[str] = Field(None, description="Склад")
    errors: Optional[str] = Field(None, description="Категории ошибок")
    payment_suspended: Optional[bool] = Field(None, description="Платеж по документу приостановлен", alias="paymentSuspended")
    status: Optional[str] = Field(None, description="Статус")
    payment_orders: Optional[str] = Field(None, description="Номера платежных поручений", alias="paymentOrders")
    payer: Optional[str] = Field(None, description="Плательщик")
    order_number: Optional[str] = Field(None, description="Номер заказа", alias="orderNumber")
    order_date: Optional[datetime.datetime] = Field(None, description="Дата заказа", alias="orderDate")


class InvoiceItems(BaseModelSchemaODM):
    items: Optional[List[InvoiceItem]] = Field(description="Табличная часть")


class InvoiceData(InvoiceItems, InvoiceHeader):
    pass


class InvoicesData(BaseModelSchemaODM):
    total_count: int = Field(description="Общее количество ТТН", alias="totalCount")
    invoices: Optional[List[InvoiceHeader]] = Field(description="Список ТТН")


class InvoicesRegisterHeader(BaseModelSchemaODM):
    id: str = Field(description="Идентификатор реестра")
    number: Optional[str] = Field(description="Номер реестра")
    date: Optional[datetime.datetime] = Field(description="Дата реестра")
    status: Optional[str] = Field(description="Статус реестра")
    number_documents: Optional[int] = Field(description="Количество документов в реестре", alias="numberDocuments")
    completed: Optional[int] = Field(description="Отработано накладных в реестре")
    date_start: Optional[Union[datetime.datetime, str]] = Field(description="Дата начала работы с реестром", alias="dateStart")
    errors: Optional[bool] = Field(description="В накладных реестра имеются ошибки")
    editable: Optional[bool] = Field(description="Доступность реестра для редактирования")


class InvoicesRegisterItem(BaseModelSchemaODM):
    invoice_id: str = Field(description="Идентификатор накладной", alias="invoiceId")
    invoice_number: Optional[str] = Field(description="Номер накладной", alias="invoiceNumber")
    invoice_date: Optional[datetime.datetime] = Field(description="Дата накладной", alias="invoiceDate")
    supplier_invoice_number: Optional[str] = Field(description="Номер ТТН поставщика", alias="supplierInvoiceNumber")
    errors: Optional[bool] = Field(description="В накладной реестра имеются ошибки")


class RegisterItems(BaseModelSchemaODM):
    items: Optional[List[InvoicesRegisterItem]] = Field(description="Табличная часть")


class InvoicesRegisterData(RegisterItems, InvoicesRegisterHeader):
    pass


class InvoicesStatisticData(BaseModelSchemaODM):
    reporting_date: Optional[datetime.datetime] = Field(description="Дата начала статистики", alias="reportingDate")
    sent: Optional[int] = Field(description="Количество отправленных поставщиком реестров")
    accepted: Optional[int] = Field(description="Количество принятых бухгалтером реестров")
    completed: Optional[int] = Field(description="Отработано накладных в реестрах")
    number_documents: Optional[int] = Field(description="Количество документов в реестрах", alias="numberDocuments")


class InvoicesRegisterStatusData(BaseModelSchemaODM):
    id: str = Field(description="Идентификатор реестра")
    status: Optional[str] = Field(description="Статус реестра")

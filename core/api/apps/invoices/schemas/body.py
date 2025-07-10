import datetime
from typing import List, Optional, Union

from pydantic import BaseModel, Field, field_validator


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


class InvoicesQueryParams(BaseModel):
    """Schema for invoice query parameters"""

    supplier_id: Optional[str] = Field(None, description="Код поставщика", alias="supplierId")
    date_from: Optional[datetime.date] = Field(None, description="Период с...", alias="dateFrom")
    date_to: Optional[datetime.date] = Field(None, description="Период по...", alias="dateTo")
    error: Optional[bool] = Field(True, description="С ошибками")
    limit: Optional[int] = Field(None, description="Количество записей")
    offset: Optional[int] = Field(None, description="Сдвиг")
    sort: Optional[str] = Field(None, description="Поле сортировки")
    firms: Optional[str] = Field(None, description="Список организаций")
    cities: Optional[str] = Field(None, description="Список городов")
    stores: Optional[str] = Field(None, description="Список магазинов")
    store_formats: Optional[str] = Field(None, description="Список кодов направлений сети", alias="storeFormats")
    storages: Optional[str] = Field(None, description="Список складов")
    errors: Optional[str] = Field(None, description="Список ошибок")
    statuses: Optional[str] = Field(None, description="Список статусов")
    payment_date_from: Optional[datetime.date] = Field(None, description="Период с...", alias="paymentDateFrom")
    payment_date_to: Optional[datetime.date] = Field(None, description="Период по...", alias="paymentDateTo")
    order_number: Optional[str] = Field(None, description="Номер заказа", alias="orderNumber")
    number: Optional[str] = Field(None, description="Номер ПН", alias="number")
    supplier_invoice_number: Optional[str] = Field(None, description="Номер ТТН", alias="supplierInvoiceNumber")
    sum: Union[float, str, None] = Field(None, description="Фильтр по сумме")
    supplier_invoice_sum: Union[float, str, None] = Field(
        None, description="Фильтр по сумме ТТН", alias="supplierInvoiceSum"
    )

    @field_validator("sum", "supplier_invoice_sum")
    def not_empty_string(cls, v) -> Optional[float]:
        if not v:
            return None
        return float(v)

    def to_service_params(self) -> dict:
        """Convert query params to service parameters format"""
        params = {}

        # Add non-null parameters with proper key mapping
        field_mapping = {
            "limit": "limit",
            "offset": "offset",
            "sort": "sort",
            "firms": "firms",
            "cities": "cities",
            "stores": "stores",
            "store_formats": "storeFormats",
            "storages": "storages",
            "errors": "errors",
            "statuses": "statuses",
            "payment_date_from": "paymentDateFrom",
            "payment_date_to": "paymentDateTo",
            "order_number": "orderNumber",
            "number": "number",
            "supplier_invoice_number": "supplierInvoiceNumber",
            "sum": "sum",
            "supplier_invoice_sum": "supplierInvoiceSum",
        }

        for field_name, param_key in field_mapping.items():
            value = getattr(self, field_name)
            if value is not None:
                # Handle date conversion
                if field_name in ("payment_date_from", "payment_date_to"):
                    params[param_key] = str(value)
                else:
                    params[param_key] = value

        return params

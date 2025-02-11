from typing import List

from core.api.apps.invoices.schemas.data import (
    InvoiceData,
    InvoicesData,
    InvoicesFiltersData,
    InvoicesRegisterData,
    InvoicesRegisterHeader,
    InvoicesRegisterStatusData,
    InvoicesStatisticData,
)
from core.base.schemas.responses import SuccessResponseData


class GetInvoicesFiltersSuccessResponseData(SuccessResponseData):
    """Списки допустимых значений фильтров"""

    data: InvoicesFiltersData


class GetInvoicesSuccessResponseData(SuccessResponseData):
    """Список накладных"""

    data: InvoicesData


class GetInvoiceSuccessResponseData(SuccessResponseData):
    """Данные накладной"""

    data: InvoiceData


class GetInvoicesRegistersSuccessResponseData(SuccessResponseData):
    """Список реестров накладных"""

    data: List[InvoicesRegisterHeader]


class GetInvoicesStatisticSuccessResponseData(SuccessResponseData):
    """Статистика сервиса"""

    data: InvoicesStatisticData


class GetInvoicesRegisterSuccessResponseData(SuccessResponseData):
    """Данные реестра"""

    data: InvoicesRegisterData


class GetStatusRegisterSuccessResponseData(SuccessResponseData):
    """Статус реестра"""

    data: InvoicesRegisterStatusData


class GetExcelSuccessResponseData(SuccessResponseData):
    """Excel"""

    data: str

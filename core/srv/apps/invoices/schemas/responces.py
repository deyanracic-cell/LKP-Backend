from typing import List
from core.base.schemas.responses import SuccessResponseData
from core.srv.apps.invoices.schemas.data import InvoiceData, InvoicesRegisterData, InvoicesRegisterStatusData, \
    InvoicesStatisticData, InvoicesData


class GetInvoicesSuccessResponseData(SuccessResponseData):
    """Список накладных"""
    data: InvoicesData


class GetInvoiceSuccessResponseData(SuccessResponseData):
    """Данные накладной"""
    data: InvoiceData


class GetInvoicesRegistersSuccessResponseData(SuccessResponseData):
    """Список реестров накладных"""
    data: List[InvoicesRegisterData]


class GetInvoicesStatisticSuccessResponseData(SuccessResponseData):
    """Статистика сервиса"""
    data: InvoicesStatisticData


class GetInvoicesRegisterSuccessResponseData(SuccessResponseData):
    """Данные реестра"""
    data: InvoicesRegisterData


class GetStatusRegisterSuccessResponseData(SuccessResponseData):
    """Статус реестра"""
    data: InvoicesRegisterStatusData

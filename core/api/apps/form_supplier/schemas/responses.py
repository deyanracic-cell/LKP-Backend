from typing import List, Optional

from core.api.apps.form_supplier.schemas.body import FormSupplierBody, FormSupplierActiveData
from core.api.apps.form_supplier.schemas.data import SupplierByNameData, OrganizationTypeData, ValueLabelData, \
    FreeDeliveryData, TempModeData, TaxSystemData, FileData, FileUploadData, CityData, ContactData
from core.base.schemas.responses import SuccessResponseData


class SupplierByNameSuccessResponseData(SuccessResponseData):
    data: List[SupplierByNameData]


class OrganizationTypesSuccessResponseData(SuccessResponseData):
    data: List[OrganizationTypeData]


class ValueLabelSuccessResponseData(SuccessResponseData):
    data: List[ValueLabelData]


class CitiesSuccessResponseData(SuccessResponseData):
    data: List[CityData]


class FreeDeliverySuccessResponseData(SuccessResponseData):
    data: List[FreeDeliveryData]


class TempModesSuccessResponseData(SuccessResponseData):
    data: List[TempModeData]


class TaxSystemsSuccessResponseData(SuccessResponseData):
    data: List[TaxSystemData]


class ContactsSuccessResponseData(SuccessResponseData):
    data: List[ContactData]


class FileListSuccessResponseData(SuccessResponseData):
    data: List[FileData]


class FileUploadSuccessResponseData(SuccessResponseData):
    data: FileUploadData


class FormSupplierSuccessResponseData(SuccessResponseData):
    data: Optional[FormSupplierBody]


class FormSupplierActiveSuccessResponseData(SuccessResponseData):
    data: FormSupplierActiveData

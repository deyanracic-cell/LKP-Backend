from typing import List, Optional

from core.api.apps.form_supplier.schemas.body import FormSupplierActiveData, FormSupplierBody
from core.api.apps.form_supplier.schemas.data import (
    CityData,
    CommercialTermsRuleData,
    ContactData,
    DiaDocCounteragentData,
    FileData,
    FileUploadData,
    FreeDeliveryData,
    OrganizationTypeData,
    ProviderEDOData,
    StandardFormContractData,
    SupplierByNameData,
    TaxSystemData,
    TempModeData,
    TransportCity,
    ValueLabelData,
)
from core.base.data import ObjectData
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


class CommercialTermsRuleSuccessResponseData(SuccessResponseData):
    data: List[CommercialTermsRuleData]


class ProvidersEDOSuccessResponseData(SuccessResponseData):
    data: List[ProviderEDOData]


class FormatsSuccessResponseData(SuccessResponseData):
    data: List[ObjectData]


class StandardFormContractSuccessResponseData(SuccessResponseData):
    data: List[StandardFormContractData]


class DiadocCounteragentsSuccessResponseData(SuccessResponseData):
    data: List[DiaDocCounteragentData]


class TransportCitiesResponseData(SuccessResponseData):
    data: List[TransportCity]

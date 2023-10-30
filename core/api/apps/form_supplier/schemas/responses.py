from typing import List

from core.api.apps.form_supplier.schemas.data import SupplierByNameData
from core.base.schemas.responses import SuccessResponseData


class SupplierByNameSuccessResponseData(SuccessResponseData):
    data: List[SupplierByNameData]

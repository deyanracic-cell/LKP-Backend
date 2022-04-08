from core.base.schemas.responses import SuccessResponseData
from core.undersupply.schemas.data import UndersupplyTableData


class GetUndersypplyTableSuccessResponseData(SuccessResponseData):
    data: UndersupplyTableData

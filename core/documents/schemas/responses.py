from .data import DocumentData
from core.base.schemas.responses import SuccessResponseData


class DocumentResponseData(SuccessResponseData):
    data: DocumentData
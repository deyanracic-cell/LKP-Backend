from core.base.schemas.responses import SuccessResponseData
from core.api.apps.documents.schemas.data import DocumentData


class DocumentResponseData(SuccessResponseData):
    data: DocumentData

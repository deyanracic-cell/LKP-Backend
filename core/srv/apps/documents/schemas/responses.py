from core.base.schemas.responses import SuccessResponseData
from core.srv.apps.documents.schemas.data import DocumentData


class DocumentResponseData(SuccessResponseData):
    data: DocumentData

import abc
from core.srv.apps.documents.models import Documents
from core.srv.apps.documents.schemas.data import DocumentData
from core.srv.db.mongodb import engine


class AbstractDocuments(abc.ABC):

    @abc.abstractmethod
    async def get_document(self, code: str = None) -> DocumentData:
        """Метод для получения документа"""


class DocumentsService(AbstractDocuments):

    async def get_document(self, code=None):
        document = await engine.find_one(Documents, Documents.code == code, Documents.enabled == True)
        return document if document else []

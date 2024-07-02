import abc
from core.api.apps.documents.models import Documents
from core.api.apps.documents.schemas.data import DocumentData
from core.srv.db.mongodb import engine


class AbstractDocuments(abc.ABC):

    @abc.abstractmethod
    async def get_document(self, code: str = None) -> DocumentData:
        """Метод для получения документа"""


class DocumentsService(AbstractDocuments):

    async def get_document(self, code=None):
        document = await engine.find_one(Documents, Documents.code == code, Documents.enabled == True)
        doc = document if document else Documents(id='commercialSecret',
                                                  code='commercialSecret',
                                                  title='Коммерческая тайна')
        return doc.model_dump()

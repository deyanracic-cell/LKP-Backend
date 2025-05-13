import abc
from typing import List

from core.api.apps.tutorials.models import Tutorial
from core.api.apps.tutorials.schemas.data import TutorialsData
from core.srv.db.mongodb import engine


class AbstractTutorials(abc.ABC):

    @abc.abstractmethod
    async def get_tutorials(self) -> List[TutorialsData]:
        """Метод для получения баннеров"""


class TutorialsService(AbstractTutorials):

    async def get_tutorials(self):
        items = await engine.find(Tutorial)
        return TutorialsData.many_from_odm(items)

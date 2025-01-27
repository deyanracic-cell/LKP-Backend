import dataclasses

from loguru import logger
from odmantic import ObjectId

from core.srv.db.repositories.tasks import TasksMongoRepository
from core.srv.services.core.services import BaseService
from core.srv.services.loggers import services_pipeline_logger


@dataclasses.dataclass
class TasksService(BaseService):
    """
    Сервис для работы с задачами
    """

    _name: str
    _tasks_repository: TasksMongoRepository

    @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def get_tasks(self):
        self.app_logger.logger.debug(f"Получаем задачи {self._name}...")
        return await self._tasks_repository.get_tasks_by_name(self._name)

    @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def add(self, data=None, priority: int = 100):
        self.app_logger.logger.debug(f"Добавляем новую задачу {self._name}...")
        return await self._tasks_repository.add(self._name, data, priority)

    @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def delete(self, task):
        self.app_logger.logger.debug("Удаляем задачу...")
        return await self._tasks_repository.delete(task)

    @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def delete_task_by_id(self, _id: ObjectId):
        self.app_logger.logger.debug("Удаляем задачу...")
        return await self._tasks_repository.delete_task_by_id(_id)

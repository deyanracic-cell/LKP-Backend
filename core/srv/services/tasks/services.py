import dataclasses

from loguru import logger
from odmantic import ObjectId

from core.base.models import Task
from core.srv.db.repositories.tasks import TasksMongoRepository
from core.srv.services.core.services import BaseService
from core.srv.services.loggers import services_pipeline_logger


@dataclasses.dataclass
class TasksService(BaseService):
    """
    Сервис для работы с задачами
    """
    # _tasks_repository: TasksMongoRepository
    #
    # @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    # async def add(self, name: str, data=None, priority: int = 100):
    #     self.app_logger.logger.debug(f'Добавляем новую задачу {name}...')
    #     return await self._tasks_repository.add(name, data, priority)
    #
    # @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    # async def delete(self, task: Task):
    #     self.app_logger.logger.debug('Удаляем задачу...')
    #     return await self._tasks_repository.delete(task)
    #
    # @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    # async def delete_task_by_id(self, _id: ObjectId):
    #     self.app_logger.logger.debug('Удаляем задачу...')
    #     return await self._tasks_repository.delete_task_by_id(_id)

import dataclasses

from odmantic import ObjectId

from core.base.models import AbstractTask
from core.srv.db.mongodb import engine
from core.srv.db.repositories.core.base import BaseRepository


@dataclasses.dataclass
class TasksMongoRepository(BaseRepository):
    _model: any

    async def save(self, task) -> AbstractTask:
        """Сохранить задачу в БД"""
        return await engine.save(task)

    async def add(self, name: str, data, priority: int):
        task = self._model(name=name, priority=priority, data=data)

        return await engine.save(task)

    async def get_tasks_by_name(self, name: str) -> [AbstractTask]:
        """Получить задачи из БД"""
        return await engine.find(self._model, self._model.name == name, sort=self._model.priority.asc())

    async def delete(self, task: AbstractTask):
        """Удалить задачу из БД"""
        return await engine.delete(task)

    async def delete_task_by_id(self, _id: ObjectId):
        """Удалить задачу из БД по id"""
        task = await engine.find_one(self._model, self._model.id == _id)
        if task:
            await engine.delete(task)

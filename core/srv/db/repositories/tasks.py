from odmantic import ObjectId

from core.base.models import Task
from core.srv.db.mongodb import engine
from core.srv.db.repositories.core.base import BaseRepository


class TasksMongoRepository(BaseRepository):
    _model = Task

    async def save(self, task: Task) -> Task:
        """Сохранить задачу в БД"""
        return await engine.save(task)

    async def add(self, name: str, data, priority: int):
        task = Task(name=name, priority=priority, data=data)
        return await engine.save(task)

    async def get_tasks_by_name(self, name: str) -> [Task]:
        """Получить задачи из БД"""
        return await engine.find(self._model, self._model.name == name, self._model.priority)

    async def delete(self, task: Task):
        """Удалить задачу из БД"""
        return await engine.delete(task)

    async def delete_task_by_id(self, _id: ObjectId):
        """Удалить задачу из БД по id"""
        task = await engine.find_one(self._model, self._model.id == _id)
        if task:
            await engine.delete(task)

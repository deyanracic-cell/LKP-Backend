from typing import Optional

from odmantic import Model, EmbeddedModel, ObjectId

from core.base.models import AbstractTask, AbstractTaskData


class UploadUserTo1CTaskData(EmbeddedModel, AbstractTaskData):
    user_login: str


class UploadUserTo1CTask(Model, AbstractTask):
    name: str
    priority: int
    data: Optional[UploadUserTo1CTaskData]

    class Config:
        collection = "task"



from typing import Optional, List

from odmantic import Model, EmbeddedModel, ObjectId

from core.api.apps.user_managers.models import AccessGroup, AccessGroupOperation
from core.base.models import AbstractTask, AbstractTaskData


class UploadUserTo1CTaskData(EmbeddedModel, AbstractTaskData):
    user_login: str


class UploadUserTo1CTask(Model, AbstractTask):
    name: str
    priority: int
    data: Optional[UploadUserTo1CTaskData]

    class Config:
        collection = "task"


class UpdateAccessGroupIn1CTaskData(EmbeddedModel, AbstractTaskData):
    access_groups: Optional[List[AccessGroup]] = []
    access_group_operations: Optional[List[AccessGroupOperation]] = []


class UpdateAccessGroupIn1CTask(Model, AbstractTask):
    name: str
    priority: int
    data: Optional[UpdateAccessGroupIn1CTaskData]

    class Config:
        collection = "task"




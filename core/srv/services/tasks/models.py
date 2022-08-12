from typing import Optional

from odmantic import Model, EmbeddedModel, ObjectId


class UploadUserTo1CTaskData(EmbeddedModel):
    user_login: str


class UploadUserTo1CTask(Model):
    name: str
    priority: int
    data: Optional[UploadUserTo1CTaskData]

    class Config:
        collection = "task"



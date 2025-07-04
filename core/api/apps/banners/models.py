from typing import List, Optional

from odmantic import Field, Model, ObjectId


class Banner(Model):
    """
    Модель баннеров
    """

    id: str = Field(primary_field=True)
    name: str
    background: str = ""
    title: str
    enabled: Optional[bool] = True
    priority: int = 100
    innerHTML: str = ""
    roles: List[ObjectId] = []
    attachments: List[str] = []

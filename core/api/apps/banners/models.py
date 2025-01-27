from typing import Optional

from odmantic import Field, Model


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

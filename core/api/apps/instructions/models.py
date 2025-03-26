from typing import Optional

from odmantic import Field, Model


class Instructions(Model):
    """
    Модель инструкций
    """

    id: str = Field(primary_field=True)
    router: str
    title: str
    path: str
    enabled: Optional[bool] = True

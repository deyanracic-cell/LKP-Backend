from typing import Optional

from odmantic import Field, Model


class Documents(Model):
    """
    Модель документов для публикации
    """

    id: str = Field(primary_field=True)
    code: str
    # name: str
    background: str = ""
    title: str
    enabled: Optional[bool] = True
    innerHTML: str = ""
    file_path: Optional[str] = ""

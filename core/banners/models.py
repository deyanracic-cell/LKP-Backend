from typing import Any, Dict, List, Optional, Union

from odmantic import Field, Model, ObjectId


# class Banner_Line(Model):
#     """
#     Модель строки баннера
#     """
#     text: str
#     bold: bool = False
#     highlight: bool = False
#     link: str


class Banner(Model):
    """
    Модель баннеров
    """
    id: str = Field(primary_field=True)
    name: str
    background: str = ''
    title: str
    # lines: Optional[List[Banner_Line]]
    enabled: Optional[bool] = True
    priority: int = 100
    innerHTML : str = ''


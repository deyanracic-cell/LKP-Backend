from typing import Any, List, Optional, Dict, Union
from odmantic import Model, ObjectId, Field


class Banner_Line(Model):
    """
    Модель строки баннера
    """
    text: str
    bold: bool = False
    highlight: bool = False
    link: str


class Banner(Model):
    """
    Модель баннеров
    """
    id: str = Field(primary_field=True)
    name: str
    background: str
    title: str
    lines: Optional[List[Banner_Line]]
    enabled: Optional[bool] = True
    priority: int = 100


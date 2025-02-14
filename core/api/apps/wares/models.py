from typing import Optional

from odmantic import Field, Model


class WaresGroup(Model):
    segment_id: str = Field(description="Уникальный идентификатор сегмента")
    name: str = Field(description="Наименование сегмента")
    number: str = Field(description="Номер сегмента")
    code: int = Field(description="Код сегмента")
    deferral: int = Field(description="Отсрочка")
    groupcode: Optional[str] = Field(None, description="Код группы")

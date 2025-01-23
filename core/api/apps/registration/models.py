from typing import Optional

from odmantic import Field, Model


class PartnerType(Model):
    """
    Модель типов компаний для регистрации
    """

    code: str = Field(primary_field=True)
    name: str
    active: Optional[bool] = True

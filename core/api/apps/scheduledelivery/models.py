from typing import Optional

from odmantic import Field, Model


class Settings(Model):
    """
    Модель настроек пользователя в ГП
    """

    login: str = Field(primary_field=True)
    crash_by_region: Optional[bool] = False
    crash_by_city: Optional[bool] = False

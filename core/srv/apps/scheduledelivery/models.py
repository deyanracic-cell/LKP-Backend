from typing import Any, Dict, List, Optional, Union

from odmantic import Field, Model, ObjectId


class Settings(Model):
    """
    Модель настроек пользователя в ГП
    """
    login: str = Field(primary_field=True)
    crash_by_region: Optional[bool] = False
    crash_by_city: Optional[bool] = False


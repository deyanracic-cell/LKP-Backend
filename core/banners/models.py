from typing import Any, List, Optional, Dict, Union
from odmantic import Model, ObjectId, Field
from ..srv.security.security import get_password_hash, verify_password


class Banner(Model):
    """
    Модель баннеров главной страницы
    """

    file_name: str = Field(max_length=250)
    title: str = Field(max_length=50)
    text: Optional[List[str]] = []
    enabled: Optional[bool] = True
    order: int = 100


class BannerSettings(Model):
    """
    Модель настроек баннеров главной страницы
    """

    speed: int = 2000
    autoplay_speed: int = 10000
    dot_position: str = 'right'

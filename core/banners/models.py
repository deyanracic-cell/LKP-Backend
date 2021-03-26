from typing import Any, List, Optional, Dict, Union
from odmantic import Model, ObjectId, Field
from ..srv.security.security import get_password_hash, verify_password


class Banner(Model):
    """
    Модель баннеров
    """
    file_name: str = Field(primary_field=True)
    text_json: Optional[List[str]] = []
    enabled: Optional[bool] = False

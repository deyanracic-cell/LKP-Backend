from typing import Optional, List
from pydantic import BaseModel


class AccessModel(BaseModel):
    endpoint: str
    method: str


class RoleModel(BaseModel):
    id: str
    name: str
    disabled: Optional[bool] = False
    access: List[AccessModel]


class PermissionModel(BaseModel):
    roles: List[RoleModel]

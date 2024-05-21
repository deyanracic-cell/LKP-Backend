import abc
from typing import List, Optional

from odmantic import Model, ObjectId
from pydantic import TypeAdapter

from core.base.schemas.core import BaseModelSchema


class BaseModelSchemaODM(BaseModelSchema, metaclass=abc.ABCMeta):
    """
    <!---
    Базовый абстрактный класс для схем, которые основаны на моделях odmantic

    Благодаря `BaseConfigSchema` для всех полей схемы, описанных в snake_case,
    автоматически будут созданы aliases в camelCase
    -->
    """

    id: Optional[ObjectId | str] = None

    @classmethod
    def from_odm(cls, obj: Model):
        """Создать экземпляр схемы из модели odmantic"""
        return TypeAdapter(cls).validate_python(obj)

    @classmethod
    def from_list_odm(cls, obj_list: List[Model]):
        """Создать экземпляры схемы из списка моделей odmantic"""
        return TypeAdapter(List[cls]).validate_python([item.model_dump() for item in obj_list])

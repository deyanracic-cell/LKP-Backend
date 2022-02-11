import abc
from typing import List
from odmantic import Model
from core.base.schemas.core import BaseModelSchema


class BaseModelSchemaODM(BaseModelSchema, metaclass=abc.ABCMeta):
    """
    <!---
    Базовый абстрактный класс для схем, которые основаны на моделях odmantic

    Благодаря `BaseConfigSchema` для всех полей схемы, описанных в snake_case,
    автоматически будут созданы aliases в camelCase
    -->
    """

    @classmethod
    def from_odm(cls, obj: Model):
        """Создать экземпляр схемы из модели odmantic"""
        return cls(obj)  # type: ignore

    @classmethod
    def from_list_odm(cls, obj_list: List[Model]):
        """Создать экземпляры схемы из списка моделей odmantic"""
        return [cls.from_odm(obj) for obj in obj_list]

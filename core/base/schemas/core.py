import abc

import stringcase
from odmantic.bson import BSON_TYPES_ENCODERS
from pydantic import BaseModel


class BaseConfigSchema:
    """Базовый конфиг схемы"""
    json_encoders = BSON_TYPES_ENCODERS
    alias_generator = stringcase.camelcase
    populate_by_name = True


class BaseModelSchema(BaseModel, metaclass=abc.ABCMeta):
    """
    <!---
    Базовый абстрактный класс для схем

    Благодаря `BaseConfigSchema` для всех полей схемы, описанных в snake_case,
    автоматически будут созданы aliases в camelCase

    На данный момент отлично используется для описания схем данных,
    которые возвращаются клиенту в поле `data` класса ResponseData (и его наследников)
    -->
    """

    class Config(BaseConfigSchema):
        pass

    @classmethod
    def many_from_odm(cls, orm_items):
        return [
            cls.from_odm(item)
            for item in orm_items
        ]

    @classmethod
    def from_odm(cls, orm_item):
        return cls.from_orm(orm_item)

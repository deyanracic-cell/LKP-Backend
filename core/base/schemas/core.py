import abc

import stringcase
from odmantic.bson import BSON_TYPES_ENCODERS
from pydantic import BaseModel


class BaseConfigSchema:
    """Базовый конфиг схемы"""
    json_encoders = BSON_TYPES_ENCODERS
    alias_generator = stringcase.camelcase
    allow_population_by_field_name = True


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

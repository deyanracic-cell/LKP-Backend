from typing import List, Union

from pydantic import Field

from core.base.schemas.core import BaseModelSchema


class ResponseData(BaseModelSchema):
    """
    Базовая модель данных для ответа клиенту api
    """
    result_code: int = Field(..., description="Код результата. Если `0`, то успех, иначе результат требует "
                                              "дополнительной обработки/внимания на "
                                              "стороне клиента")
    messages: List[str] = Field(default_factory=list, description="Сообщения")
    data: Union[dict, List] = Field(default_factory=dict, description="Основные данные")


class SuccessResponseData(ResponseData):
    """
    Модель данных для успешного ответа клиенту api
    """
    result_code: int = Field(0, description="Код результата. Если `0`, то успех, иначе результат требует "
                                            "дополнительной обработки/внимания на "
                                            "стороне клиента")
    messages: List[str] = Field(["ok"], description="Сообщения")


class ErrorResponseData(ResponseData):
    """
    Модель данных для ответа об ошибке клиенту api
    """
    result_code: int = Field(1, description="Код результата. Если `0`, то успех, иначе результат требует "
                                            "дополнительной обработки/внимания на "
                                            "стороне клиента")
    messages: List[str] = Field(["error message"], description="Сообщения")

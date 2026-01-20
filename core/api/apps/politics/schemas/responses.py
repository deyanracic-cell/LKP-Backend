from typing import List

from core.base.schemas.responses import SuccessResponseData

from .data import PoliticsData


class PoliticsResponseData(SuccessResponseData):
    """Успешный ответ со списком политик компании."""

    data: List[PoliticsData]

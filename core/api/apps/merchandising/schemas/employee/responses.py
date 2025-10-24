from typing import List, Optional
from uuid import UUID

from core.base.schemas.responses import SuccessResponseData

from .data import MerchandiserData, MerchandiserPhotoData, MerchandiserShortData, MerchandiserStatusData


class MerchandiserListSuccessResponseData(SuccessResponseData):
    """Список мерчендайзеров с пагинацией"""

    data: List[MerchandiserShortData]
    total: int


class MerchandiserSuccessResponseData(SuccessResponseData):
    """Данные мерчендайзера"""

    data: MerchandiserData


class MerchandiserCreateSuccessResponseData(SuccessResponseData):
    """Результат создания мерчендайзера"""

    data: MerchandiserData


class MerchandiserUpdateSuccessResponseData(SuccessResponseData):
    """Результат обновления мерчендайзера"""

    data: MerchandiserData


class MerchandiserStatusSuccessResponseData(SuccessResponseData):
    """Статус мерчендайзера"""

    data: MerchandiserStatusData


class MerchandiserPhotoSuccessResponseData(SuccessResponseData):
    """Фото мерчендайзера"""

    data: MerchandiserPhotoData


class MerchandiserDeleteSuccessResponseData(SuccessResponseData):
    """Результат удаления мерчендайзера"""

    data: Optional[UUID] = None

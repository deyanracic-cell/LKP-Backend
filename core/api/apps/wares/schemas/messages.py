from typing import Optional

from pydantic import Field

from core.srv.services.kafka.schemas.messages import KafkaMessageData


class SegmentData(KafkaMessageData):
    """Сегмент, вложенный в сообщение Kafka"""

    id: str = Field(description="Уникальный идентификатор сегмента")
    name: str = Field(description="Наименование сегмента")
    number: str = Field(description="Номер сегмента")
    code: Optional[int] = Field(None, description="Код группы")


class WaresGroupsKafkaMessageData(KafkaMessageData):
    """Модель данных из Kafka"""

    segment: SegmentData
    deferral: int = Field(description="Отсрочка")

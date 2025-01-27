from typing import List, Optional

from pydantic import Field

from core.srv.services.kafka.schemas.messages import KafkaMessageData


class FormStatusKafkaMessageData(KafkaMessageData):
    Offer_id: int
    Status: str
    Error: Optional[List[str]] = Field(default=None)
    NotCriticalErrors: Optional[List[str]] = Field(default=None)

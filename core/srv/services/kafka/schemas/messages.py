import dataclasses
from typing import List, Optional

from pydantic import BaseModel, Field


class KafkaMessageData(BaseModel):
    test: str


class KafkaMessage(BaseModel):
    key: Optional[str] = Field(alias='Key')
    is_partition_eof: Optional[bool] = Field(alias='IsPartitionEOF')
    value: Optional[str] = Field(alias='Value')


@dataclasses.dataclass
class KafkaMessages(BaseModel):
    records: List[KafkaMessageData]

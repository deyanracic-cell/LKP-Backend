import dataclasses
from typing import List

from pydantic import BaseModel, Field


class KafkaMessageData(BaseModel):
    test: str


class KafkaMessage(BaseModel):
    key: str = Field(..., alias='Key')
    is_partition_eof: bool = Field(..., alias='IsPartitionEOF')
    value: str = Field(..., alias='Value')


@dataclasses.dataclass
class KafkaMessages(BaseModel):
    records: List[KafkaMessageData]

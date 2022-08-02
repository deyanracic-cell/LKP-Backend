import dataclasses
from pydantic import BaseModel, Field


class KafkaMessageData(BaseModel):
    pass


class KafkaMessage(BaseModel):
    key: str = Field(..., alias='Key')
    is_partition_eof: str = Field(..., alias='IsPartitionEOF')
    value: str


@dataclasses.dataclass
class KafkaMessages(BaseModel):
    records: [KafkaMessageData]

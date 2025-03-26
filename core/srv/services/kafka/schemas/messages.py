import dataclasses
from typing import List, Optional, Sequence, Tuple

from pydantic import BaseModel, Field


class KafkaMessageData(BaseModel):
    pass


class KafkaMessage(BaseModel):
    key: Optional[str] = Field(alias="Key")
    # is_partition_eof: Optional[bool] = Field(alias='IsPartitionEOF')
    value: Optional[str] = Field(alias="Value")
    headers: Sequence[Tuple[str, bytes]]


@dataclasses.dataclass
class KafkaMessages(BaseModel):
    records: List[KafkaMessageData]

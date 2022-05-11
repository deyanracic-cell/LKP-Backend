from typing import List

from .data import InstructionData
from core.base.schemas.responses import SuccessResponseData


class InstructionResponseData(SuccessResponseData):
    data: List[InstructionData]

from typing import List

from core.base.schemas.responses import SuccessResponseData

from .data import InstructionData


class InstructionResponseData(SuccessResponseData):
    data: List[InstructionData]

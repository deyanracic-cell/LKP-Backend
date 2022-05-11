from .data import InstructionData
from core.base.schemas.responses import SuccessResponseData


class InstructionResponseData(SuccessResponseData):
    data: InstructionData

from fastapi import APIRouter
from core.base.schemas.responses import ErrorResponseData
from core.srv.db.mongodb import engine
from .models import Instructions
from .schemas.responses import InstructionResponseData

router = APIRouter()


@router.get("",
            responses={
                200: {"model": InstructionResponseData, "description": "Success found document"},
                400: {"model": ErrorResponseData, "description": "Found document error"}
            })
async def get_instruction():
    instruction = await engine.find(Instructions, Instructions.enabled == True)
    instruction = instruction if instruction else []
    return InstructionResponseData(data=instruction)

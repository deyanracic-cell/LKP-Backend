from fastapi import APIRouter
from core.base.schemas.responses import ErrorResponseData
from core.srv.db.mongodb import engine
from .models import Instructions
from .schemas.responses import InstructionResponseData

router = APIRouter()


@router.get("/{router_name}",
            responses={
                200: {"model": InstructionResponseData, "description": "Success found document"},
                400: {"model": ErrorResponseData, "description": "Found document error"}
            })
async def get_instruction(router_name: str):
    instruction = await engine.find_one(Instructions, Instructions.router == router_name, Instructions.enabled == True)
    instruction = instruction if instruction else []
    return InstructionResponseData(data=instruction)

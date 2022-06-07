import abc
from typing import List
from core.srv.apps.instructions.models import Instructions
from core.srv.apps.instructions.schemas.data import InstructionData
from core.srv.db.mongodb import engine


class AbstractInstructions(abc.ABC):

    @abc.abstractmethod
    async def get_instructions(self) -> List[InstructionData]:
        """Метод для получения инструкций сервисов"""


class InstructionsService(AbstractInstructions):

    async def get_instructions(self):
        instructions = await engine.find(Instructions, Instructions.enabled == True)
        return instructions if instructions else []

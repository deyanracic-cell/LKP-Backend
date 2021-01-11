from motor.motor_asyncio import AsyncIOMotorClient
from odmantic import AIOEngine
from core.srv.config import DB_NAME


engine = AIOEngine(motor_client=AsyncIOMotorClient(), database=DB_NAME)

from motor.motor_asyncio import AsyncIOMotorClient
from odmantic import AIOEngine

from core.srv.config import DB_NAME

client = AsyncIOMotorClient('10.21.11.198', 27017)
engine = AIOEngine(motor_client=client, database=DB_NAME)

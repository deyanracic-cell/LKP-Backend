from motor.motor_asyncio import AsyncIOMotorClient
from odmantic import AIOEngine
from core.srv.config import DB_NAME, MONGODB_IP

client = AsyncIOMotorClient(MONGODB_IP, 27017)
engine = AIOEngine(motor_client=client, database=DB_NAME)

from core.srv.db.mongodb import engine
from core.api.apps.auth.models import User, Service
import asyncio


async def to_db():

    collection = engine.get_collection(User)

    collection.update_many({'refresh_token': None},
                           {'$set': {'services': ["test"]}})


loop = asyncio.get_event_loop()
loop.run_until_complete(to_db())
loop.close()

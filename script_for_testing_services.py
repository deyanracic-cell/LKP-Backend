from core.srv.db.mongodb import engine
from core.auth.models import User, Service
import asyncio


async def to_db():

    async for user in engine.find(User):
        user.services = []
        if not user.refresh_token:
            user.services = ['test', 'new_service']
        await engine.save(user)


loop = asyncio.get_event_loop()
loop.run_until_complete(to_db())
loop.close()

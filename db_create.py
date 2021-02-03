import asyncio

from core.srv.db.mongo_utils import first_config

loop = asyncio.get_event_loop()
loop.run_until_complete(first_config())
loop.close()

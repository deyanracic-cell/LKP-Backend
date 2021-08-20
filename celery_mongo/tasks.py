import asyncio

from celery import Celery
from celery.schedules import crontab

from core.srv.config import MONGODB_URL

BROKER_URL = f'{MONGODB_URL}/celery'

celery = Celery(broker="redis://localhost:6379/0")

celery.config_from_object('celery_mongo.celeryconfig')


async def test():
    await asyncio.sleep(5)


@celery.task
def exchange_portal_task():
    loop = asyncio.get_event_loop()
    loop.run_until_complete(test())
    return True


celery.conf.beat_schedule = {
    'add-every-60-min_exchange_portal': {
        'task': 'celery_mongo.tasks.exchange_portal_task',
        'schedule': crontab(minute=30)
    },

}

celery.conf.timezone = 'Asia/Vladivostok'

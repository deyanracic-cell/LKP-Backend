import asyncio

from celery import Celery
from celery.schedules import crontab

from core.creating_suppliers.suppliers_handlers import UserSuppliersDBHandler
# from core.srv.jobs.run_delete_user_sended_sms_result import run_delete_user_sended_sms_result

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


# @celery.task
# def delete_user_sended_sms_result():
#     loop = asyncio.get_event_loop()
#     loop.run_until_complete(run_delete_user_sended_sms_result())
#     return True


@celery.task
def user_creation_task():
    user_suppliers_db_handler = UserSuppliersDBHandler()
    loop = asyncio.get_event_loop()
    loop.run_until_complete(user_suppliers_db_handler.create_or_update_user())
    return True


celery.conf.beat_schedule = {
    'add-every-60-min_exchange_portal': {
        'task': 'celery_mongo.tasks.exchange_portal_task',
        'schedule': crontab(minute=30)
    },
    'add-every-60-min_del_sms_result': {
        'task': 'celery_mongo.tasks.delete_user_sended_sms_result',
        'schedule': crontab(minute=20)
    },
    'add-every-1-min': {
        'task': 'celery_mongo.tasks.user_creation_task',
        'schedule': crontab(minute='*/1')
    },
}

celery.conf.timezone = 'Asia/Vladivostok'

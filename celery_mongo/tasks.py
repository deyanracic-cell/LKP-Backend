import asyncio

from celery import Celery
from celery.schedules import crontab
from loguru import logger

from core.api.apps.user_managers.user_managers import User1CApiManager
from core.srv.config import MONGODB_URL, REDIS_URL
from core.srv.di.utils import DIUtils
from core.srv.jobs.exchange_lkp_1c import run_exchange_lkp_1c
from core.srv.jobs.load_order_history_from_kafka import load_order_history_from_kafka
from core.srv.jobs.load_wares_groups_from_kafka import load_wares_groups_from_kafka
from core.srv.jobs.remove_old_forms import remove_old_forms
from core.srv.jobs.run_delete_user_sended_sms_result import run_delete_user_sended_sms_result
from core.srv.jobs.update_form_status_from_kafka import update_form_status_from_kafka

BROKER_URL = f"{MONGODB_URL}/celery"

celery = Celery(broker=REDIS_URL + "/0")

celery.config_from_object("celery_mongo.celeryconfig")

containers = DIUtils.initialize_containers()


async def kafka_tasks():
    tasks = (
        update_form_status_from_kafka(),
        load_wares_groups_from_kafka(),
    )
    await asyncio.gather(*tasks)


async def test():
    await asyncio.sleep(5)


@celery.task
def exchange_portal_task():
    logger.info("Try to exchange portal task")
    loop = asyncio.get_event_loop()
    loop.run_until_complete(test())
    logger.info("Exchange portal task done")
    return True


@celery.task
def delete_user_sended_sms_result():
    logger.info("Try to delete user sended sms result task")
    loop = asyncio.get_event_loop()
    loop.run_until_complete(run_delete_user_sended_sms_result())
    logger.info("Delete user sended sms result task done")
    return True


@celery.task
def user_to_1c_task():
    """
    Задача для создания и изменения пользователя
    """
    logger.info("Try to convert user to 1c task")
    user_1c_api = User1CApiManager()
    loop = asyncio.get_event_loop()
    loop.run_until_complete(user_1c_api.start_work_cycle())
    logger.info("Convert user to 1c task done")
    return True


@celery.task
def load_order_history_from_kafka_task():
    logger.info("Try to load order history from kafka task")
    loop = asyncio.get_event_loop()
    loop.run_until_complete(load_order_history_from_kafka())
    logger.info("Load order history from kafka task done")
    return True


@celery.task
def exchange_lkp_1c_task():
    """
    Регламентное задание для трансфера данных из 1С
    """
    logger.info("Try to exchange lkp 1c task")
    loop = asyncio.get_event_loop()
    loop.run_until_complete(run_exchange_lkp_1c())
    logger.info("Exchange lkp 1c task done")
    return True


@celery.task
def exchange_with_kafka_task():
    """
    Обновление статусов анкеты из kafka
    """
    logger.info("Try to exchange with kafka task")
    loop = asyncio.get_event_loop()
    loop.run_until_complete(kafka_tasks())
    logger.info("Exchange without kafka task done")
    return True


@celery.task
def remove_old_forms_task():
    """
    Обновление статусов анкеты из kafka
    """
    logger.info("Try to remove old forms task")
    loop = asyncio.get_event_loop()
    loop.run_until_complete(remove_old_forms())
    logger.info("Remove old forms task done")
    return True


celery.conf.beat_schedule = {
    "add-every-60-min_exchange_portal": {
        "task": "celery_mongo.tasks.exchange_portal_task",
        "schedule": crontab(minute="30"),
    },
    "add-every-60-min_del_sms_result": {
        "task": "celery_mongo.tasks.delete_user_sended_sms_result",
        "schedule": crontab(minute="20"),
    },
    "user-to-1c-every-10-min": {
        "task": "celery_mongo.tasks.user_to_1c_task",
        "schedule": crontab(minute="*/10"),
        "options": {"retry": True},
    },
    "load-order_history-every-5-min": {
        "task": "celery_mongo.tasks.load_order_history_from_kafka_task",
        "schedule": crontab(minute="*/5"),
        "options": {"retry": True},
    },
    "load-order_history-every-10-min": {
        "task": "celery_mongo.tasks.exchange_lkp_1c_task",
        "schedule": crontab(minute="*/10"),
        "options": {"retry": True},
    },
    "update-form-status-every-10-min": {
        "task": "celery_mongo.tasks.exchange_with_kafka_task",
        "schedule": crontab(minute="*/10"),
    },
    "remove-old-forms-every-day": {
        "task": "celery_mongo.tasks.remove_old_forms_task",
        "schedule": crontab(hour="0", minute="0"),
    },
}

celery.conf.timezone = "Asia/Vladivostok"

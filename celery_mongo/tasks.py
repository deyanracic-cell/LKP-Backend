import asyncio
from datetime import datetime

from celery import Celery
from celery.schedules import crontab
from loguru import logger

from core.api.apps.user_managers.user_managers import User1CApiManager
from core.srv.config import MONGODB_URL, REDIS_URL
from core.srv.db.mongodb import engine
from core.srv.di.utils import DIUtils
from core.srv.jobs.load_order_history_from_kafka import load_order_history_from_kafka
from core.srv.jobs.load_wares_groups_from_kafka import load_wares_groups_from_kafka
from core.srv.jobs.remove_old_forms import remove_old_forms
from core.srv.jobs.run_delete_user_sended_sms_result import run_delete_user_sended_sms_result
from core.srv.jobs.update_form_status_from_kafka import update_form_status_from_kafka
from core.srv.services.client_1c.containers import Client1cContainer
from core.srv.settings import settings

BROKER_URL = f"{MONGODB_URL}/celery"

celery = Celery(broker=REDIS_URL + "/0")

celery.config_from_object("celery_mongo.celeryconfig")

containers = DIUtils.initialize_containers()


async def kafka_tasks():
    logger.info("Try to get statuses and wares groups from Kafka")
    tasks = (
        update_form_status_from_kafka(),
        load_wares_groups_from_kafka(),
    )
    await asyncio.gather(*tasks)
    logger.info("Exchange Kafka task done")
    return True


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
    client1c_service = Client1cContainer().service()
    user_1c_api = User1CApiManager(client1c_service)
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


@celery.task
def retry_corportal_requests_task():
    """Повтор неудачных запросов к CorePortal."""
    logger.info("Запуск задачи повтора запросов к CorePortal")
    loop = asyncio.get_event_loop()
    loop.run_until_complete(retry_corportal_requests())
    logger.info("Задача повтора запросов к CorePortal завершена")
    return True


@celery.task
def cleanup_old_corportal_logs_task():
    """Очистка старых логов CorePortal (старше 1 месяца)."""
    logger.info("Запуск задачи очистки старых логов CorePortal")
    loop = asyncio.get_event_loop()
    loop.run_until_complete(cleanup_old_corportal_logs())
    logger.info("Задача очистки старых логов CorePortal завершена")
    return True


async def retry_corportal_requests():
    """Повтор ожидающих запросов к CorePortal."""
    from core.srv.services.corportal.log_service import CorePortalLogService
    from core.srv.services.external_services_container import ExternalServicesContainer

    try:
        pending_logs = await CorePortalLogService.get_pending_retries(limit=50)
        logger.info(f"Найдено {len(pending_logs)} ожидающих повтора запросов к CorePortal")

        if not pending_logs:
            return

        external_services = ExternalServicesContainer()
        corportal_service = external_services.corportal_service()

        for log_entry in pending_logs:
            try:
                logger.info(
                    f"Повтор запроса к CorePortal: {log_entry.correlation_id} "
                    f"(попытка {log_entry.retry_count + 1}/{log_entry.max_retries})"
                )

                log_entry.status = "processing"
                log_entry.updated_at = datetime.utcnow()
                await engine.save(log_entry)

                if log_entry.http_method == "POST" and "registration" in log_entry.endpoint:
                    await corportal_service.register_partner(
                        registration_data=log_entry.payload, user_id=log_entry.user_id
                    )
                elif log_entry.http_method == "POST" and "formSupplier" in log_entry.endpoint:
                    await corportal_service.save_form(form_data=log_entry.payload, user_id=log_entry.user_id)
                elif log_entry.http_method == "DELETE":
                    user_data = log_entry.payload.get("user", {})
                    await corportal_service.delete_user(
                        inn=log_entry.payload.get("inn", ""),
                        name=log_entry.payload.get("name", ""),
                        fio=user_data.get("fio", ""),
                        phone=user_data.get("phone", ""),
                        email=user_data.get("email", ""),
                        user_id=log_entry.user_id,
                    )
                else:
                    logger.warning(f"Неизвестный тип запроса для повтора: {log_entry.http_method} {log_entry.endpoint}")
                    continue

                logger.info(f"Повтор успешен для {log_entry.correlation_id}")

            except Exception as e:
                logger.error(f"Повтор не удался для {log_entry.correlation_id}: {e}")

    except Exception as e:
        logger.error(f"Ошибка в retry_corportal_requests: {e}")


async def cleanup_old_corportal_logs():
    """Очистка логов CorePortal старше 1 месяца."""
    from core.srv.services.corportal.log_service import CorePortalLogService

    try:
        deleted_count = await CorePortalLogService.cleanup_old_logs(days=30)
        logger.info(f"Очищено {deleted_count} старых логов CorePortal")
        return deleted_count
    except Exception as e:
        logger.error(f"Ошибка в cleanup_old_corportal_logs: {e}")
        return 0


# Создаем расписание в зависимости от режима DEBUG
if settings.DEBUG:
    # В режиме отладки: задачи обмена данными выполняются каждые 30 минут
    beat_schedule = {
        "add-every-60-min_exchange_portal": {
            "task": "celery_mongo.tasks.exchange_portal_task",
            "schedule": crontab(minute="30"),
        },
        "add-every-60-min_del_sms_result": {
            "task": "celery_mongo.tasks.delete_user_sended_sms_result",
            "schedule": crontab(minute="20"),
        },
        "user-to-1c-every-30-min": {
            "task": "celery_mongo.tasks.user_to_1c_task",
            "schedule": crontab(minute="*/30"),
            "options": {"retry": True},
        },
        "load-order_history-every-30-min": {
            "task": "celery_mongo.tasks.load_order_history_from_kafka_task",
            "schedule": crontab(minute="*/30"),
            "options": {"retry": True},
        },
        "update-form-status-every-30-min": {
            "task": "celery_mongo.tasks.exchange_with_kafka_task",
            "schedule": crontab(minute="*/30"),
        },
        "remove-old-forms-every-day": {
            "task": "celery_mongo.tasks.remove_old_forms_task",
            "schedule": crontab(hour="0", minute="0"),
        },
        "retry-corportal-requests-every-5-min": {
            "task": "celery_mongo.tasks.retry_corportal_requests_task",
            "schedule": crontab(minute="*/5"),
        },
        "cleanup-old-corportal-logs-every-day": {
            "task": "celery_mongo.tasks.cleanup_old_corportal_logs_task",
            "schedule": crontab(hour="2", minute="0"),
        },
    }
else:
    # В production режиме: стандартное расписание
    beat_schedule = {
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
        "update-form-status-every-10-min": {
            "task": "celery_mongo.tasks.exchange_with_kafka_task",
            "schedule": crontab(minute="*/10"),
        },
        "remove-old-forms-every-day": {
            "task": "celery_mongo.tasks.remove_old_forms_task",
            "schedule": crontab(hour="0", minute="0"),
        },
        "retry-corportal-requests-every-5-min": {
            "task": "celery_mongo.tasks.retry_corportal_requests_task",
            "schedule": crontab(minute="*/5"),
        },
        "cleanup-old-corportal-logs-every-day": {
            "task": "celery_mongo.tasks.cleanup_old_corportal_logs_task",
            "schedule": crontab(hour="2", minute="0"),
        },
    }

celery.conf.beat_schedule = beat_schedule

celery.conf.timezone = "Asia/Vladivostok"

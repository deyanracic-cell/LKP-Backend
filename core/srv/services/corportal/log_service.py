"""Сервис логирования обмена с CorePortal."""

import hashlib
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from loguru import logger

from core.api.apps.auth.models import User
from core.api.apps.corportal.models import CorePortalLog
from core.api.apps.customer.models import Customer
from core.srv.db.mongodb import engine


class CorePortalLogService:
    """Сервис логирования запросов к CorePortal API."""

    @staticmethod
    def generate_correlation_id(user_id: str, endpoint: str, timestamp: Optional[datetime] = None) -> str:
        """Генерация уникального correlation ID."""
        if timestamp is None:
            timestamp = datetime.utcnow()
        key_string = f"{user_id}:{endpoint}:{timestamp.isoformat()}"
        return hashlib.sha256(key_string.encode()).hexdigest()[:32]

    @staticmethod
    async def create_log_entry(
        user_id: str,
        request_type: str,
        http_method: str,
        endpoint: str,
        payload: Dict[str, Any],
        customer_id: Optional[str] = None,
    ) -> CorePortalLog:
        """Создание записи лога для исходящего запроса."""
        correlation_id = CorePortalLogService.generate_correlation_id(user_id, endpoint)

        # Пытаемся получить данные пользователя из MongoDB
        user = await engine.find_one(User, User.login == user_id)

        if user:
            # Пользователь существует - берем данные из MongoDB
            user_name = user.name
            user_email = user.email
            user_phone = user.phone
        else:
            # Пользователь еще не создан (новая регистрация) - берем из payload
            user_data = payload.get("user", {})
            user_name = user_data.get("name")
            user_email = user_data.get("email") or user_id
            user_phone = user_data.get("phone")

        # Получаем данные контрагента
        customer_name = None
        customer_inn = None

        if user and user.current_customer:
            # Если пользователь существует - берем контрагента из его профиля
            customer = await engine.find_one(Customer, Customer.id == user.current_customer)
            if customer:
                customer_name = customer.name
                customer_inn = customer.inn
        elif not user:
            # Если пользователя нет (новая регистрация) - берем из payload
            customer_name = payload.get("name")
            customer_inn = payload.get("inn")

        log_entry = CorePortalLog(
            user_id=user_id,
            customer_id=customer_id,
            user_name=user_name,
            user_email=user_email,
            user_phone=user_phone,
            customer_name=customer_name,
            customer_inn=customer_inn,
            request_type=request_type,
            http_method=http_method,
            endpoint=endpoint,
            payload=payload,
            correlation_id=correlation_id,
            status="pending",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        try:
            await engine.save(log_entry)
            logger.info(
                f"Создана запись лога CorePortal: {correlation_id} " f"({request_type}, {http_method} {endpoint})"
            )
            return log_entry
        except Exception as e:
            logger.error(f"Не удалось создать запись лога: {e}")
            raise

    @staticmethod
    async def update_log_success(
        log_entry: CorePortalLog,
        response_code: int,
        response_message: str,
        response_body: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Обновление лога успешным ответом."""
        log_entry.status = "success"
        log_entry.response_code = response_code
        log_entry.response_message = response_message
        log_entry.response_body = response_body or {}
        log_entry.processed_at = datetime.utcnow()
        log_entry.updated_at = datetime.utcnow()

        await engine.save(log_entry)
        logger.info(f"Обновлен лог {log_entry.correlation_id} с успехом")

    @staticmethod
    async def update_log_failure(
        log_entry: CorePortalLog,
        response_code: Optional[int],
        error_message: str,
        response_body: Optional[Dict[str, Any]] = None,
        schedule_retry: bool = True,
    ) -> None:
        """Обновление лога ошибкой и планирование повтора."""
        log_entry.response_code = response_code
        log_entry.response_message = error_message[:500]
        log_entry.response_body = response_body or {}
        log_entry.error_message = error_message
        log_entry.updated_at = datetime.utcnow()

        if schedule_retry and log_entry.retry_count < log_entry.max_retries:
            log_entry.status = "retrying"
            log_entry.retry_count += 1

            base_delay = 5
            delay_minutes = base_delay * (2 ** (log_entry.retry_count - 1))
            delay_minutes = min(delay_minutes, 60)
            log_entry.next_retry_at = datetime.utcnow() + timedelta(minutes=delay_minutes)

            logger.warning(
                f"Запланирован повтор {log_entry.retry_count}/{log_entry.max_retries} "
                f"для лога {log_entry.correlation_id} на {log_entry.next_retry_at}"
            )
        else:
            log_entry.status = "failed"
            log_entry.processed_at = datetime.utcnow()
            logger.error(
                f"Лог {log_entry.correlation_id} окончательно не удался " f"после {log_entry.retry_count} попыток"
            )

        await engine.save(log_entry)

    @staticmethod
    async def get_pending_retries(limit: int = 100) -> list[CorePortalLog]:
        """Получение логов ожидающих повтора."""
        now = datetime.utcnow()
        return await engine.find(
            CorePortalLog,
            (CorePortalLog.status == "retrying") & (CorePortalLog.next_retry_at <= now),
            limit=limit,
        )

    @staticmethod
    async def cleanup_old_logs(days: int = 30) -> int:
        """Удаление логов старше указанного количества дней."""
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        result = await engine.get_collection(CorePortalLog).delete_many({"created_at": {"$lt": cutoff_date}})
        deleted_count = result.deleted_count
        logger.info(f"Очищено {deleted_count} старых логов CorePortal (>{days} дней)")
        return deleted_count

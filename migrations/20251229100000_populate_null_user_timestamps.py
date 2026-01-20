"""
Миграция: Заполнение пустых полей created_at, updated_at, authorized_at значением 01.01.1970.

Эта миграция обрабатывает существующие записи User, у которых временные метки
не заполнены (null) или отсутствуют, и устанавливает им значение 01.01.1970.
"""

import logging
from datetime import datetime

from mongodb_migrations.base import BaseMigration

logger = logging.getLogger(__name__)


class Migration(BaseMigration):
    """Заполнение пустых временных меток значением 01.01.1970."""

    def upgrade(self):
        """Заполнение null/отсутствующих временных меток датой 01.01.1970."""
        logger.info("Начало миграции заполнения пустых временных меток...")

        # Дата 01.01.1970 00:00:00 UTC
        default_date = datetime(1970, 1, 1, 0, 0, 0)

        stats = {
            "created_at_updated": 0,
            "updated_at_updated": 0,
            "authorized_at_updated": 0,
            "total_users_processed": 0,
        }

        # Обработка created_at
        result = self.db["user"].update_many(
            {"$or": [{"created_at": {"$exists": False}}, {"created_at": None}]},
            {"$set": {"created_at": default_date}},
        )
        stats["created_at_updated"] = result.modified_count
        logger.info(f"Обновлено created_at для {result.modified_count} пользователей")

        # Обработка updated_at
        result = self.db["user"].update_many(
            {"$or": [{"updated_at": {"$exists": False}}, {"updated_at": None}]},
            {"$set": {"updated_at": default_date}},
        )
        stats["updated_at_updated"] = result.modified_count
        logger.info(f"Обновлено updated_at для {result.modified_count} пользователей")

        # Обработка authorized_at
        result = self.db["user"].update_many(
            {"$or": [{"authorized_at": {"$exists": False}}, {"authorized_at": None}]},
            {"$set": {"authorized_at": default_date}},
        )
        stats["authorized_at_updated"] = result.modified_count
        logger.info(f"Обновлено authorized_at для {result.modified_count} пользователей")

        # Подсчет общего количества обработанных пользователей
        stats["total_users_processed"] = self.db["user"].count_documents({})

        logger.info(
            f"Миграция завершена успешно. "
            f"Обработано пользователей: {stats['total_users_processed']}, "
            f"обновлено created_at: {stats['created_at_updated']}, "
            f"обновлено updated_at: {stats['updated_at_updated']}, "
            f"обновлено authorized_at: {stats['authorized_at_updated']}"
        )

    def downgrade(self):
        """
        Откат миграции: установка обратно в null для полей с датой 01.01.1970.

        ВНИМАНИЕ: Откатывает только те поля, которые были установлены в 01.01.1970.
        """
        logger.info("Откат миграции: установка временных меток обратно в null...")

        default_date = datetime(1970, 1, 1, 0, 0, 0)

        # Откат created_at
        result = self.db["user"].update_many(
            {"created_at": default_date},
            {"$set": {"created_at": None}},
        )
        logger.info(f"Откачено created_at для {result.modified_count} пользователей")

        # Откат updated_at
        result = self.db["user"].update_many(
            {"updated_at": default_date},
            {"$set": {"updated_at": None}},
        )
        logger.info(f"Откачено updated_at для {result.modified_count} пользователей")

        # Откат authorized_at
        result = self.db["user"].update_many(
            {"authorized_at": default_date},
            {"$set": {"authorized_at": None}},
        )
        logger.info(f"Откачено authorized_at для {result.modified_count} пользователей")

        logger.info("Откат миграции завершен")

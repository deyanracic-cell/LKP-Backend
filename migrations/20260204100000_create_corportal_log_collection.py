"""
Миграция: Создание коллекции логов обмена с CorePortal.

Создает коллекцию для логирования всех запросов к CorePortal API с индексами
для эффективного поиска и отчетности.

Changelog:
- Создание коллекции 'corportal_log'
- Составной индекс (status, next_retry_at) для очереди повторов
- Индекс created_at для временных запросов и очистки
- Индекс user_id для фильтрации по пользователю
- Индекс correlation_id (unique) для проверки идемпотентности
- Идемпотентна: можно запускать многократно
"""

from loguru import logger
from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    """Создание коллекции логов CorePortal и индексов."""

    def upgrade(self):
        """Создание коллекции и индексов."""
        logger.info("Начало создания коллекции логов CorePortal...")

        if "corportal_log" not in self.db.list_collection_names():
            self.db.create_collection("corportal_log")
            logger.info("Создана коллекция 'corportal_log'")
        else:
            logger.info("Коллекция 'corportal_log' уже существует")

        self._create_indexes()

        logger.info("Миграция CorePortalLog завершена")

    def _create_indexes(self):
        """Создание индексов для коллекции corportal_log."""
        existing_indexes = [idx["name"] for idx in self.db.corportal_log.list_indexes()]

        if "status_1_next_retry_at_1" not in existing_indexes:
            self.db.corportal_log.create_index(
                [("status", 1), ("next_retry_at", 1)],
                name="status_1_next_retry_at_1",
            )
            logger.info("Создан составной индекс (status, next_retry_at)")
        else:
            logger.info("Индекс (status, next_retry_at) уже существует")

        if "created_at_1" not in existing_indexes:
            self.db.corportal_log.create_index("created_at")
            logger.info("Создан индекс по 'created_at'")
        else:
            logger.info("Индекс по 'created_at' уже существует")

        if "user_id_1" not in existing_indexes:
            self.db.corportal_log.create_index("user_id")
            logger.info("Создан индекс по 'user_id'")
        else:
            logger.info("Индекс по 'user_id' уже существует")

        if "correlation_id_1" not in existing_indexes:
            self.db.corportal_log.create_index("correlation_id", unique=True)
            logger.info("Создан уникальный индекс по 'correlation_id'")
        else:
            logger.info("Индекс по 'correlation_id' уже существует")

        if "status_1" not in existing_indexes:
            self.db.corportal_log.create_index("status")
            logger.info("Создан индекс по 'status'")
        else:
            logger.info("Индекс по 'status' уже существует")

    def downgrade(self):
        """Удаление коллекции и индексов."""
        logger.info("Откат создания коллекции логов CorePortal...")

        if "corportal_log" in self.db.list_collection_names():
            self.db.corportal_log.drop()
            logger.info("Удалена коллекция 'corportal_log'")
        else:
            logger.info("Коллекция 'corportal_log' не существует")

        logger.info("Откат завершен")

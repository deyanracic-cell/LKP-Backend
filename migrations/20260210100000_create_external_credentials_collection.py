"""Миграция создания коллекции external_credentials для хранения учетных данных внешних API."""

from loguru import logger
from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    """Создание коллекции external_credentials для хранения credentials внешних API."""

    def upgrade(self):
        """Создание коллекции (без инициализации)."""
        logger.info("Начало миграции создания коллекции external_credentials...")

        if "external_credentials" not in self.db.list_collection_names():
            self.db.create_collection("external_credentials")
            logger.info("Создана коллекция 'external_credentials'")
        else:
            logger.info("Коллекция 'external_credentials' уже существует")

        logger.info("Миграция завершена успешно")

    def downgrade(self):
        """Откат миграции - удаление коллекции."""
        logger.info("Откат создания коллекции external_credentials...")

        if "external_credentials" in self.db.list_collection_names():
            self.db.external_credentials.drop()
            logger.info("Коллекция 'external_credentials' удалена")
        else:
            logger.info("Коллекция 'external_credentials' не существует")

        logger.info("Откат завершен")

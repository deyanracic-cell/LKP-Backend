"""Миграция для добавления permissions для external_credentials эндпоинтов."""

from loguru import logger
from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    """Добавление permissions для управления external API credentials."""

    permissions_data = [
        {"_id": "67700001a1b2c3d4e5f60001", "endpoint": "admin", "method": "GET"},
        {"_id": "67700001a1b2c3d4e5f60002", "endpoint": "admin", "method": "POST"},
        {"_id": "67700001a1b2c3d4e5f60003", "endpoint": "admin", "method": "DELETE"},
    ]

    def upgrade(self):
        """Добавление новых permissions."""
        logger.info("Начало миграции добавления permissions для external_credentials...")

        if "permission" not in self.db.list_collection_names():
            self.db.create_collection("permission")
            logger.info("Создана коллекция 'permission'")

        for perm in self.permissions_data:
            existing = self.db.permission.find_one({"_id": perm["_id"]})

            if existing:
                logger.info(f"Permission {perm['_id']} уже существует, обновление...")
                self.db.permission.update_one({"_id": perm["_id"]}, {"$set": perm})
            else:
                logger.info(f"Создание permission {perm['_id']}: {perm['endpoint']} {perm['method']}")
                self.db.permission.insert_one(perm)

        logger.info("Миграция завершена успешно")

    def downgrade(self):
        """Откат миграции - удаление permissions."""
        logger.info("Откат добавления permissions для external_credentials...")

        if "permission" in self.db.list_collection_names():
            perm_ids = [perm["_id"] for perm in self.permissions_data]
            result = self.db.permission.delete_many({"_id": {"$in": perm_ids}})
            logger.info(f"Удалено {result.deleted_count} permissions")
        else:
            logger.info("Коллекция 'permission' не существует")

        logger.info("Откат завершен")

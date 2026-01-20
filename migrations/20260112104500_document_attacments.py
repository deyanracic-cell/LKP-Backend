import logging

from mongodb_migrations.base import BaseMigration

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class Migration(BaseMigration):
    def upgrade(self):
        """
        Миграция для заполнения поля 'attachments' модели Documents из поля 'file_path'.
        """
        if "documents" not in self.db.list_collection_names():
            logger.warning("Коллекция documents не найдена, пропускаем миграцию")
            return

        processed_count = 0
        migrated_count = 0
        error_count = 0
        logger.info("=== Начинаем миграцию заполнения поля attachments в Documents ===")

        cursor = self.db.documents.find({"file_path": {"$exists": True, "$ne": None}})
        for doc in cursor:
            file_path = doc.get("file_path", "")
            doc_id = str(doc["_id"])

            if not file_path:
                logger.warning(f"Пропускаем документ {doc_id} без file_path")
                continue

            # Извлекаем имя файла из пути
            current_filename = file_path.split("/")[-1] if "/" in file_path else file_path

            # Формируем структуру для attachments
            attachments_data = {
                "file_name": current_filename,
                "file_url": file_path,
                "uploaded_at": "2025-01-01T00:00:00.000000",
                "file_size": 0,
                "content_type": "application/octet-stream",
            }

            try:
                self.db.documents.update_one(
                    {"_id": doc["_id"]},
                    {
                        "$set": {
                            "attachments": [attachments_data],
                        },
                    },
                )
                migrated_count += 1
                logger.info(f"Обновлен документ {doc_id} с attachments")
                logger.info(f"  Старый file_path: {file_path}")
                logger.info(f"  Новый attachments: {attachments_data}")
            except Exception as e:
                logger.error(f"Ошибка обновления документа {doc_id}: {e}")
                error_count += 1

            processed_count += 1

        logger.info("=== Миграция заполнения поля attachments в Documents завершена ===")
        logger.info("Статистика:")
        logger.info(f"    Обработано документов: {processed_count}")
        logger.info(f"    Мигрировано документов: {migrated_count}")
        logger.info(f"    Ошибок: {error_count}")

        if migrated_count > 0:
            logger.info(f"Успешно обновлено {migrated_count} документов")
        else:
            logger.info("Документы для миграции не найдены или уже обновлены")

    def downgrade(self):
        """
        Откат миграции: удаляет поле attachments и восстанавливает file_path.
        """
        if "documents" not in self.db.list_collection_names():
            logger.warning("Коллекция documents не найдена, пропускаем откат")
            return

        logger.info("=== Начинаем откат миграции для поля attachments в Documents ===")
        cursor = self.db.documents.find({"attachments": {"$exists": True, "$ne": None}})

        processed_count = 0
        downgraded_count = 0
        error_count = 0

        for doc in cursor:
            doc_id = str(doc["_id"])
            attachments = doc.get("attachments", [])

            if not attachments:
                logger.warning(f"Пропускаем документ {doc_id} без attachments")
                continue

            first_attachment = attachments[0] if isinstance(attachments, list) and len(attachments) > 0 else None
            if not first_attachment:
                logger.warning(f"Пропускаем документ {doc_id} без данных в attachments")
                continue

            file_path = first_attachment.get("file_url", "")
            if not file_path:
                logger.warning(f"Пропускаем документ {doc_id} без file_url в attachments")
                continue

            try:
                self.db.documents.update_one(
                    {"_id": doc["_id"]}, {"$set": {"file_path": file_path}, "$unset": {"attachments": ""}}
                )
                downgraded_count += 1
                logger.info(f"Откат обновлен документ {doc_id} с file_path")
            except Exception as e:
                logger.error(f"Ошибка отката документа {doc_id}: {e}")
                error_count += 1

            processed_count += 1

        logger.info("=== Откат миграции для поля attachments в Documents завершен ===")
        logger.info("Статистика:")
        logger.info(f"    Обработано документов: {processed_count}")
        logger.info(f"    Откатано документов: {downgraded_count}")
        logger.info(f"    Ошибок: {error_count}")

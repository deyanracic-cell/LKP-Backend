from datetime import datetime

from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    def upgrade(self):
        """
        Миграция для замены поля date в FormSupplier на created_at, updated_at, sent_at
        """
        collection = self.db.form_supplier

        # Добавляем логирование для отслеживания прогресса
        total_docs = collection.count_documents({})
        print(f"Обрабатываем {total_docs} документов FormSupplier...")

        processed = 0

        # Обрабатываем документы батчами для оптимизации
        for doc in collection.find({}):
            update_fields = {}

            # Заполняем новые поля на основе существующего поля date
            if "date" in doc and doc["date"] is not None:
                date_value = doc["date"]

                # created_at и updated_at получают значение из date
                update_fields["created_at"] = date_value
                update_fields["updated_at"] = date_value

                # sent_at заполняется только для анкет со статусом SENT (2) и выше
                status = doc.get("status", "1")
                if status in ("2", "3", "4", "5", "6", "7", "8"):  # SENT и последующие статусы
                    update_fields["sent_at"] = date_value
                else:
                    update_fields["sent_at"] = None
            else:
                # Если date не существует или None, устанавливаем значения по умолчанию
                # ВАЖНО: Используем дату создания ObjectId если доступна
                if "_id" in doc and hasattr(doc["_id"], "generation_time"):
                    creation_time = doc["_id"].generation_time.replace(tzinfo=None)
                    update_fields["created_at"] = creation_time
                    update_fields["updated_at"] = creation_time
                else:
                    current_time = datetime.now()
                    update_fields["created_at"] = current_time
                    update_fields["updated_at"] = current_time
                update_fields["sent_at"] = None

            # Обновляем документ
            try:
                result = collection.update_one(
                    {"_id": doc["_id"]}, {"$set": update_fields, "$unset": {"date": ""}}  # Удаляем старое поле date
                )

                if result.modified_count == 1:
                    processed += 1
                    if processed % 100 == 0:
                        print(f"Обработано {processed}/{total_docs} документов...")

            except Exception as e:
                print(f"Ошибка при обработке документа {doc['_id']}: {e}")
                raise

        print(f"Миграция завершена. Обработано {processed} документов.")

    def downgrade(self):
        """
        Откат миграции - восстанавливаем поле date
        """
        collection = self.db.form_supplier

        # Добавляем логирование для отслеживания прогресса
        total_docs = collection.count_documents({})
        print(f"Откатываем {total_docs} документов FormSupplier...")

        processed = 0

        # Итерируемся по документам с оптимизацией памяти
        for doc in collection.find({}):
            # Восстанавливаем поле date из updated_at (как наиболее близкое к исходному значению)
            date_value = doc.get("updated_at")
            if date_value is None:
                date_value = doc.get("created_at")

            # Если и того и другого нет, используем текущее время
            if date_value is None:
                date_value = datetime.now()

            # Обновляем документ
            try:
                result = collection.update_one(
                    {"_id": doc["_id"]},
                    {"$set": {"date": date_value}, "$unset": {"created_at": "", "updated_at": "", "sent_at": ""}},
                )

                if result.modified_count == 1:
                    processed += 1
                    if processed % 100 == 0:
                        print(f"Откачено {processed}/{total_docs} документов...")

            except Exception as e:
                print(f"Ошибка при откате документа {doc['_id']}: {e}")
                raise

        print(f"Откат завершен. Обработано {processed} документов.")

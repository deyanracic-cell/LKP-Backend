"""
Добавление поля code_1c в Service и заполнение значениями из 1С.
"""

from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    """Добавление кодов 1С для сервисов"""

    def upgrade(self):
        """Добавление поля code_1c и заполнение значениями"""
        # Маппинг названий сервисов (title) на коды 1С
        service_codes = {
            "График поставки": "12944087",
            "Недопоставки": "349650",
            "Аутсорсинг": "2797583",
            "Ассортиментная матрица": "758692",
            "Изменение цен прайс-листа": "349651",
            "Промо-акции": "758688",
            "Формирование номенклатуры": "758687",
            "Диспетчер документов": "1565304",
            "Мерчендайзинг": "775424",
        }

        # Добавление поля code_1c со значением по умолчанию пустая строка
        self.db["service"].update_many({"code_1c": {"$exists": False}}, {"$set": {"code_1c": ""}})

        # Заполнение значений code_1c для известных сервисов
        for title, code_1c in service_codes.items():
            result = self.db["service"].update_one({"title": title}, {"$set": {"code_1c": code_1c}})

            # Логирование для отладки
            if result.matched_count == 0:
                print(f"WARNING: Service with title '{title}' not found in database")
            elif result.modified_count > 0:
                print(f"INFO: Updated service '{title}' with code_1c '{code_1c}'")

    def downgrade(self):
        """Удаление поля code_1c"""
        self.db["service"].update_many({}, {"$unset": {"code_1c": ""}})

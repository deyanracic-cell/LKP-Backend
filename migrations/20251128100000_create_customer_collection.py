"""
Миграция: Создание коллекции customer и заполнение из User.suppliers.

Данная миграция создает нормализованную коллекцию Customer (контрагенты)
для замены денормализованных данных поставщиков, разбросанных по User.suppliers.

Changelog:
- Создает коллекцию 'customer'
- Создает уникальный индекс по полю 'code'
- Создает индекс по полю 'inn' для быстрого поиска
- Извлекает уникальных поставщиков из всех User.suppliers
- Создает документы Customer с кодом и названием
- Идемпотентна: можно запускать повторно без проблем
"""

from loguru import logger
from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    """Создание и заполнение коллекции customer из существующих данных User.suppliers."""

    def upgrade(self):
        """Выполнение миграции: создание коллекции, индексов и заполнение данных."""
        logger.info("Начало миграции создания коллекции customer...")

        # Шаг 1: Создание коллекции если не существует
        if "customer" not in self.db.list_collection_names():
            self.db.create_collection("customer")
            logger.info("Создана коллекция 'customer'")
        else:
            logger.info("Коллекция 'customer' уже существует, пропуск создания")

        # Шаг 2: Создание индексов
        self._create_indexes()

        # Шаг 3: Извлечение и заполнение данных контрагентов из User.suppliers
        stats = self._populate_customers()

        logger.info(
            f"Миграция завершена. Обработано {stats['users_processed']} пользователей, "
            f"найдено {stats['unique_suppliers']} уникальных поставщиков, "
            f"создано/обновлено {stats['customers_upserted']} записей контрагентов"
        )

    def _create_indexes(self):
        """Создание необходимых индексов на коллекции customer."""
        # Уникальный индекс по полю code (первичный идентификатор)
        existing_indexes = [idx["name"] for idx in self.db.customer.list_indexes()]

        if "code_1" not in existing_indexes:
            self.db.customer.create_index("code", unique=True)
            logger.info("Создан уникальный индекс по полю 'code'")
        else:
            logger.info("Индекс по полю 'code' уже существует")

        # Неуникальный индекс по inn для быстрого поиска
        if "inn_1" not in existing_indexes:
            self.db.customer.create_index("inn")
            logger.info("Создан индекс по полю 'inn'")
        else:
            logger.info("Индекс по полю 'inn' уже существует")

    def _populate_customers(self) -> dict:
        """
        Извлечение уникальных поставщиков из User.suppliers и создание записей Customer.

        Returns
        -------
        dict
            Статистика процесса миграции
        """
        stats = {"users_processed": 0, "unique_suppliers": 0, "customers_upserted": 0, "errors": 0}

        # Сбор всех уникальных поставщиков
        unique_suppliers = {}  # code -> {"name": ..., "inn": ..., ...}

        # Получение всех пользователей с поставщиками
        users = self.db.user.find({"suppliers": {"$exists": True, "$nin": [None, []]}})

        for user in users:
            stats["users_processed"] += 1

            suppliers = user.get("suppliers")
            if not suppliers or not isinstance(suppliers, list):
                continue

            for supplier in suppliers:
                if not isinstance(supplier, dict):
                    logger.warning(f"Некорректный формат поставщика для пользователя {user.get('login')}: {supplier}")
                    stats["errors"] += 1
                    continue

                # Извлечение кода (приоритет 'supplier_code', запасной вариант 'id')
                code = supplier.get("supplier_code") or supplier.get("id")
                if not code:
                    logger.warning(f"Поставщик без кода для пользователя {user.get('login')}: {supplier}")
                    stats["errors"] += 1
                    continue

                # Конвертация кода в строку (может быть int или str)
                code = str(code)

                # Извлечение названия (приоритет 'value', запасные варианты 'name' или 'supplier_name')
                name = supplier.get("value") or supplier.get("name") or supplier.get("supplier_name") or "Неизвестно"

                # Если этого поставщика еще не видели, добавляем
                if code not in unique_suppliers:
                    unique_suppliers[code] = {
                        "code": code,
                        "name": name,
                        "inn": None,  # Будет заполнено в будущих миграциях
                        "kpp": None,
                        "address": None,
                    }

        stats["unique_suppliers"] = len(unique_suppliers)
        logger.info(
            f"Найдено {stats['unique_suppliers']} уникальных поставщиков среди {stats['users_processed']} пользователей"
        )

        # Шаг 4: Вставка/обновление контрагентов в базе данных
        for customer_data in unique_suppliers.values():
            try:
                result = self.db.customer.update_one(
                    {"code": customer_data["code"]},  # Фильтр
                    {"$set": customer_data},  # Обновление
                    upsert=True,  # Создать если не существует
                )
                if result.upserted_id or result.modified_count > 0:
                    stats["customers_upserted"] += 1
            except Exception as e:  # noqa: BLE001
                # В миграциях безопасно ловить все исключения для логирования
                logger.error(f"Ошибка при вставке/обновлении контрагента {customer_data['code']}: {e}")
                stats["errors"] += 1

        return stats

    def downgrade(self):
        """
        Откат миграции: удаление коллекции customer и индексов.

        Это безопасно, т.к. мы не изменяем User.suppliers, только читаем из него.
        """
        logger.info("Откат создания коллекции customer...")

        if "customer" in self.db.list_collection_names():
            self.db.customer.drop()
            logger.info("Коллекция 'customer' удалена")
        else:
            logger.info("Коллекция 'customer' не существует, откатывать нечего")

        logger.info("Откат завершен")

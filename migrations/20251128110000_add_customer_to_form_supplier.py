"""
Миграция: Добавление поля customer в FormSupplier.

Данная миграция добавляет ссылку на справочник Customer в модель FormSupplier
и заполняет её на основе данных из current_supplier.

Changelog:
- Добавляет поле customer: Optional[ObjectId] во все документы form_supplier
- Пытается найти соответствующий Customer по коду из current_supplier
- Заполняет customer ссылкой на ObjectId если найдено совпадение
- Сохраняет старое поле current_supplier для обратной совместимости
- Идемпотентна: можно запускать повторно без проблем
"""

from loguru import logger
from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    """Добавление поля customer в FormSupplier с заполнением из справочника Customer."""

    def upgrade(self):
        """Выполнение миграции: добавление поля customer и его заполнение."""
        logger.info("Начало миграции добавления поля customer в FormSupplier...")

        stats = {
            "forms_processed": 0,
            "customers_linked": 0,
            "customers_not_found": 0,
            "forms_without_supplier": 0,
        }

        # Получаем все анкеты
        forms = self.db.form_supplier.find({})

        for form in forms:
            stats["forms_processed"] += 1

            # Если поле customer уже существует, пропускаем
            if "customer" in form:
                logger.debug(f"Анкета {form.get('_id')} уже имеет поле customer, пропуск")
                continue

            # Инициализируем поле customer как None
            customer_id = None

            # Пытаемся найти контрагента по current_supplier
            current_supplier = form.get("current_supplier")

            if not current_supplier:
                stats["forms_without_supplier"] += 1
                logger.debug(f"Анкета {form.get('_id')} не имеет current_supplier")
            else:
                # current_supplier может быть строкой (код) или словарем
                supplier_code = None

                if isinstance(current_supplier, str):
                    supplier_code = current_supplier
                elif isinstance(current_supplier, dict):
                    # Извлекаем код из словаря
                    supplier_code = current_supplier.get("id") or current_supplier.get("supplier_code")

                if supplier_code:
                    # Конвертируем в строку
                    supplier_code = str(supplier_code)

                    # Ищем контрагента в справочнике Customer
                    customer = self.db.customer.find_one({"code": supplier_code})

                    if customer:
                        customer_id = customer["_id"]
                        stats["customers_linked"] += 1
                        logger.debug(f"Анкета {form.get('_id')} связана с контрагентом {supplier_code}")
                    else:
                        stats["customers_not_found"] += 1
                        logger.warning(
                            f"Контрагент с кодом {supplier_code} не найден в справочнике "
                            f"для анкеты {form.get('_id')}"
                        )

            # Обновляем анкету, добавляя поле customer
            self.db.form_supplier.update_one({"_id": form["_id"]}, {"$set": {"customer": customer_id}})

        logger.info(
            f"Миграция завершена. Обработано анкет: {stats['forms_processed']}, "
            f"связано с контрагентами: {stats['customers_linked']}, "
            f"контрагентов не найдено: {stats['customers_not_found']}, "
            f"анкет без поставщика: {stats['forms_without_supplier']}"
        )

    def downgrade(self):
        """
        Откат миграции: удаление поля customer из всех документов FormSupplier.

        Это безопасно, т.к. мы не изменяем current_supplier.
        """
        logger.info("Откат добавления поля customer в FormSupplier...")

        result = self.db.form_supplier.update_many({}, {"$unset": {"customer": ""}})

        logger.info(f"Удалено поле customer из {result.modified_count} анкет")
        logger.info("Откат завершен")

"""
Миграция: Заполнение полей Customer (inn, kpp, address) из FormSupplier.first_step.

Данная миграция синхронизирует данные контрагентов из анкет поставщиков
в нормализованную коллекцию Customer.

Логика:
- Для каждой FormSupplier с заполненным полем customer находим связанный Customer
- Берем данные из first_step: inn, kpp, jur_addr
- Обновляем Customer ТОЛЬКО если его поле пустое и в first_step есть непустое значение
- НЕ перезаписываем заполненные значения в Customer пустыми значениями из FormSupplier

Changelog:
- Заполняет Customer.inn из FormSupplier.first_step.inn
- Заполняет Customer.kpp из FormSupplier.first_step.kpp
- Заполняет Customer.address из FormSupplier.first_step.jur_addr
- Защита от перезаписи: обновляет только пустые поля
- Идемпотентна: можно запускать повторно
"""

from loguru import logger
from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    """Заполнение полей inn, kpp, address в Customer из FormSupplier.first_step."""

    def upgrade(self):
        """Выполнение миграции: заполнение Customer из FormSupplier.first_step."""
        logger.info("Начало миграции заполнения Customer из FormSupplier.first_step...")

        stats = {
            "forms_processed": 0,
            "customers_updated": 0,
            "customers_not_found": 0,
            "inn_filled": 0,
            "kpp_filled": 0,
            "address_filled": 0,
            "already_filled": 0,
            "errors": 0,
        }

        # Получаем все анкеты с заполненным customer
        forms = self.db.form_supplier.find({"customer": {"$ne": None}})

        for form in forms:
            stats["forms_processed"] += 1
            form_id = form["_id"]
            customer_id = form.get("customer")

            if not customer_id:
                continue

            try:
                # Находим Customer
                customer = self.db.customer.find_one({"_id": customer_id})
                if not customer:
                    stats["customers_not_found"] += 1
                    logger.warning(f"Customer {customer_id} не найден для FormSupplier {form_id}")
                    continue

                # Получаем first_step
                first_step = form.get("first_step")
                if not first_step or not isinstance(first_step, dict):
                    logger.debug(f"FormSupplier {form_id} не имеет корректного first_step, пропуск")
                    continue

                # Собираем поля для обновления
                update_fields = {}

                # Проверяем inn
                if not customer.get("inn") and first_step.get("inn"):
                    update_fields["inn"] = first_step["inn"]
                    stats["inn_filled"] += 1

                # Проверяем kpp
                if not customer.get("kpp") and first_step.get("kpp"):
                    update_fields["kpp"] = first_step["kpp"]
                    stats["kpp_filled"] += 1

                # Проверяем address (jur_addr в FormSupplier -> address в Customer)
                if not customer.get("address") and first_step.get("jur_addr"):
                    update_fields["address"] = first_step["jur_addr"]
                    stats["address_filled"] += 1

                # Обновляем Customer если есть что обновлять
                if update_fields:
                    self.db.customer.update_one({"_id": customer_id}, {"$set": update_fields})
                    stats["customers_updated"] += 1
                    logger.debug(
                        f"Обновлен Customer {customer_id} " f"(FormSupplier {form_id}): {list(update_fields.keys())}"
                    )
                else:
                    stats["already_filled"] += 1
                    logger.debug(
                        f"Customer {customer_id} уже имеет все поля заполненными " f"(FormSupplier {form_id}), пропуск"
                    )

            except Exception as e:  # noqa: BLE001
                logger.error(f"Ошибка при обработке FormSupplier {form_id} " f"и Customer {customer_id}: {e}")
                stats["errors"] += 1

        logger.info(
            f"Миграция завершена. "
            f"Обработано анкет: {stats['forms_processed']}, "
            f"обновлено контрагентов: {stats['customers_updated']}, "
            f"уже заполнено: {stats['already_filled']}, "
            f"контрагентов не найдено: {stats['customers_not_found']}, "
            f"заполнено inn: {stats['inn_filled']}, "
            f"заполнено kpp: {stats['kpp_filled']}, "
            f"заполнено address: {stats['address_filled']}, "
            f"ошибок: {stats['errors']}"
        )

    def downgrade(self):
        """
        Откат миграции невозможен.

        Мы не можем определить какие данные были в Customer до миграции,
        поэтому откат не реализован. Данные остаются как есть.
        """
        logger.warning(
            "Откат миграции populate_customer_from_form_supplier невозможен: "
            "невозможно определить исходное состояние полей Customer"
        )
        logger.info("Данные в Customer остаются без изменений")

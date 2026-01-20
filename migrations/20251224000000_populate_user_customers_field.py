"""
Миграция: Заполнение поля User.customers и User.current_customer из User.suppliers.

Данная миграция нормализует связи между пользователями и контрагентами,
заменяя денормализованные suppliers на ссылки на коллекцию Customer.

Changelog:
- Создает поле 'customers' в User (массив ObjectId ссылок на Customer)
- Создает поле 'current_customer' в User (ObjectId ссылки на текущего Customer)
- Для каждого пользователя находит соответствующие Customer по кодам из suppliers
- Заполняет customers и current_customer
- Оставляет suppliers и current_supplier для обратной совместимости
- Идемпотентна: можно запускать повторно без проблем
"""

from loguru import logger
from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    """Нормализация связей User -> Customer через поля customers и current_customer."""

    def upgrade(self):
        """Выполнение миграции: заполнение customers и current_customer."""
        logger.info("Начало миграции заполнения User.customers и User.current_customer...")

        stats = {
            "users_processed": 0,
            "users_updated": 0,
            "customers_linked": 0,
            "current_customer_set": 0,
            "suppliers_not_found": 0,
            "errors": 0,
        }

        # Получаем всех пользователей с suppliers
        users = self.db.user.find({"suppliers": {"$exists": True, "$nin": [None, []]}})

        for user in users:
            stats["users_processed"] += 1
            user_login = user.get("login", "unknown")

            try:
                # Собираем коды поставщиков
                supplier_codes = []
                suppliers = user.get("suppliers", [])

                if not isinstance(suppliers, list):
                    logger.warning(f"У пользователя {user_login} некорректный формат suppliers: {type(suppliers)}")
                    stats["errors"] += 1
                    continue

                for supplier in suppliers:
                    if not isinstance(supplier, dict):
                        continue
                    # Приоритет 'supplier_code', затем 'id'
                    code = supplier.get("supplier_code") or supplier.get("id")
                    if code:
                        supplier_codes.append(str(code))

                if not supplier_codes:
                    logger.debug(f"У пользователя {user_login} нет корректных кодов контрагентов, пропуск")
                    continue

                # Находим соответствующие Customer по кодам
                customers = list(self.db.customer.find({"code": {"$in": supplier_codes}}))
                customer_ids = [c["_id"] for c in customers]

                if not customer_ids:
                    logger.warning(
                        f"Не найдено записей Customer для пользователя {user_login} с кодами {supplier_codes}"
                    )
                    stats["suppliers_not_found"] += 1
                    continue

                # Подготовка обновления
                update_fields = {
                    "customers": customer_ids,
                }

                stats["customers_linked"] += len(customer_ids)

                # Определяем current_customer
                current_customer_id = None
                current_supplier = user.get("current_supplier")

                if current_supplier and isinstance(current_supplier, dict):
                    # Извлекаем код из current_supplier
                    current_code = current_supplier.get("supplier_code") or current_supplier.get("id")
                    if current_code:
                        current_code = str(current_code)
                        # Ищем соответствующий Customer
                        current_customer = self.db.customer.find_one({"code": current_code})
                        if current_customer:
                            current_customer_id = current_customer["_id"]
                            update_fields["current_customer"] = current_customer_id
                            stats["current_customer_set"] += 1
                        else:
                            logger.debug(
                                f"Customer с кодом {current_code} не найден для current_supplier "
                                f"пользователя {user_login}"
                            )
                elif customer_ids:
                    # Запасной вариант: если current_supplier пуст, используем первого из списка
                    current_customer_id = customer_ids[0]
                    update_fields["current_customer"] = current_customer_id
                    stats["current_customer_set"] += 1

                # Обновляем пользователя
                result = self.db.user.update_one({"_id": user["_id"]}, {"$set": update_fields})

                if result.modified_count > 0:
                    stats["users_updated"] += 1
                    logger.debug(
                        f"Обновлен пользователь {user_login}: связано контрагентов {len(customer_ids)}, "
                        f"current_customer={'установлен' if current_customer_id else 'не установлен'}"
                    )

            except Exception as e:  # noqa: BLE001
                logger.error(f"Ошибка обработки пользователя {user_login}: {e}")
                stats["errors"] += 1

        logger.info(
            f"Миграция завершена. "
            f"Обработано пользователей: {stats['users_processed']}, "
            f"обновлено: {stats['users_updated']}, "
            f"связей с Customer создано: {stats['customers_linked']}, "
            f"current_customer установлено: {stats['current_customer_set']}, "
            f"поставщиков не найдено: {stats['suppliers_not_found']}, "
            f"ошибок: {stats['errors']}"
        )

    def downgrade(self):
        """
        Откат миграции: удаление полей customers и current_customer.

        ВНИМАНИЕ: Это удалит новые поля, но оставит устаревшие suppliers и current_supplier.
        """
        logger.info("Откат миграции: удаление полей User.customers и User.current_customer...")

        result = self.db.user.update_many(
            {"$or": [{"customers": {"$exists": True}}, {"current_customer": {"$exists": True}}]},
            {"$unset": {"customers": "", "current_customer": ""}},
        )

        logger.info(f"Удалены поля customers и current_customer у {result.modified_count} пользователей")

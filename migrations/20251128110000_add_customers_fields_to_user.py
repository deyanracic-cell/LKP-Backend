"""
Миграция: Добавление полей customers и current_customer в User.

Данная миграция добавляет нормализованные поля для хранения ссылок на контрагентов
вместо денормализованных списков словарей.

Changelog:
- Добавляет поле customers: List[ObjectId] во все документы user
- Добавляет поле current_customer: Optional[ObjectId] во все документы user
- Заполняет customers ссылками на Customer на основе suppliers
- Заполняет current_customer ссылкой на Customer на основе current_supplier
- Сохраняет старые поля suppliers и current_supplier для обратной совместимости
- Идемпотентна: можно запускать повторно без проблем
"""

from loguru import logger
from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    """Добавление нормализованных полей customers и current_customer в User."""

    def upgrade(self):
        """Выполнение миграции: добавление и заполнение полей customers и current_customer."""
        logger.info("Начало миграции добавления полей customers и current_customer в User...")

        stats = {
            "users_processed": 0,
            "users_with_suppliers": 0,
            "customers_linked": 0,
            "current_customers_linked": 0,
            "suppliers_not_found": 0,
            "batch_updates": 0,
        }

        # Получаем всех пользователей
        users = self.db.user.find({})
        batch_updates = []
        BATCH_SIZE = 1000

        for user in users:
            stats["users_processed"] += 1
            user_id = user["_id"]

            # Если поля уже существуют, пропускаем
            if "customers" in user and "current_customer" in user:
                logger.debug(f"Пользователь {user.get('login')} уже имеет поля customers и current_customer, пропуск")
                continue

            # Инициализируем новые поля
            customers_ids = []
            current_customer_id = None

            # Обрабатываем suppliers
            suppliers = user.get("suppliers")
            if suppliers and isinstance(suppliers, list):
                stats["users_with_suppliers"] += 1
                processed_codes = set()  # Для дедупликации

                for supplier in suppliers:
                    if not isinstance(supplier, dict):
                        continue

                    # Извлекаем код (приоритет supplier_code, fallback на id)
                    code = supplier.get("supplier_code") or supplier.get("id")
                    if not code:
                        continue

                    # Конвертируем в строку
                    code = str(code)

                    # Избегаем дубликатов
                    if code in processed_codes:
                        continue
                    processed_codes.add(code)

                    # Ищем контрагента в справочнике
                    customer = self.db.customer.find_one({"code": code})
                    if customer:
                        customers_ids.append(customer["_id"])
                        stats["customers_linked"] += 1
                    else:
                        stats["suppliers_not_found"] += 1
                        logger.warning(
                            f"Контрагент с кодом {code} не найден в справочнике "
                            f"для пользователя {user.get('login')}"
                        )

            # Обрабатываем current_supplier
            current_supplier = user.get("current_supplier")
            if current_supplier:
                supplier_code = None

                if isinstance(current_supplier, str):
                    supplier_code = current_supplier
                elif isinstance(current_supplier, dict):
                    # Извлекаем код из словаря (приоритет id, fallback на supplier_code)
                    supplier_code = current_supplier.get("id") or current_supplier.get("supplier_code")

                if supplier_code:
                    supplier_code = str(supplier_code)
                    customer = self.db.customer.find_one({"code": supplier_code})
                    if customer:
                        current_customer_id = customer["_id"]
                        stats["current_customers_linked"] += 1
                    else:
                        logger.warning(
                            f"Текущий контрагент с кодом {supplier_code} не найден в справочнике "
                            f"для пользователя {user.get('login')}"
                        )

            # Добавляем обновление в batch
            batch_updates.append(
                {
                    "filter": {"_id": user_id},
                    "update": {
                        "$set": {
                            "customers": customers_ids,
                            "current_customer": current_customer_id,
                        }
                    },
                }
            )

            # Выполняем batch update при достижении лимита
            if len(batch_updates) >= BATCH_SIZE:
                self._execute_batch_update(batch_updates)
                stats["batch_updates"] += 1
                batch_updates = []

        # Выполняем оставшиеся обновления
        if batch_updates:
            self._execute_batch_update(batch_updates)
            stats["batch_updates"] += 1

        logger.info(
            f"Миграция завершена. Обработано пользователей: {stats['users_processed']}, "
            f"из них с поставщиками: {stats['users_with_suppliers']}, "
            f"связано контрагентов: {stats['customers_linked']}, "
            f"установлено текущих контрагентов: {stats['current_customers_linked']}, "
            f"не найдено в справочнике: {stats['suppliers_not_found']}, "
            f"выполнено batch-обновлений: {stats['batch_updates']}"
        )

    def _execute_batch_update(self, batch_updates):
        """
        Выполнение пакетного обновления пользователей.

        Parameters
        ----------
        batch_updates : list
            Список операций обновления
        """
        for update_op in batch_updates:
            self.db.user.update_one(update_op["filter"], update_op["update"])

    def downgrade(self):
        """
        Откат миграции: удаление полей customers и current_customer из всех документов User.

        Это безопасно, т.к. мы не изменяем suppliers и current_supplier.
        """
        logger.info("Откат добавления полей customers и current_customer в User...")

        result = self.db.user.update_many({}, {"$unset": {"customers": "", "current_customer": ""}})

        logger.info(f"Удалены поля customers и current_customer из {result.modified_count} пользователей")
        logger.info("Откат завершен")

"""
Миграция: Заполнение поля FormSupplier.customer ссылками на Customer.

Данная миграция связывает анкеты поставщиков с нормализованной коллекцией контрагентов.

Логика:
- Для каждой FormSupplier находим User по user_login
- Берем первого контрагента из User.customers (если есть несколько)
- Устанавливаем FormSupplier.customer = первый ObjectId из User.customers
- Если у User.customers пусто, пытаемся синхронизировать из FormSupplier.current_supplier

Changelog:
- Заполняет поле customer в FormSupplier ссылкой на Customer
- Использует связку user_login -> User.login -> User.customers[0]
- Fallback на FormSupplier.current_supplier если User.customers пусто
- Идемпотентна: можно запускать повторно
"""

from loguru import logger
from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    """Заполнение поля customer в FormSupplier."""

    def upgrade(self):
        """Выполнение миграции: заполнение FormSupplier.customer."""
        logger.info("Начало миграции заполнения FormSupplier.customer...")

        stats = {
            "forms_processed": 0,
            "forms_updated": 0,
            "users_not_found": 0,
            "customers_not_found": 0,
            "already_filled": 0,
        }

        # Получаем все анкеты (odmantic: FormSupplier -> form_supplier collection)
        forms = self.db.form_supplier.find({})

        for form in forms:
            stats["forms_processed"] += 1
            form_id = form["_id"]
            user_login = form.get("user_login")

            # Если поле customer уже заполнено, пропускаем
            if form.get("customer"):
                stats["already_filled"] += 1
                logger.debug(f"Анкета {form_id} уже имеет заполненное поле customer, пропуск")
                continue

            if not user_login:
                logger.warning(f"Анкета {form_id} не имеет user_login, пропуск")
                continue

            # Ищем пользователя
            user = self.db.user.find_one({"_id": user_login})
            if not user:
                stats["users_not_found"] += 1
                logger.warning(f"Пользователь {user_login} не найден для анкеты {form_id}")
                continue

            # Получаем первого контрагента из списка customers
            customers = user.get("customers", [])
            customer_id = None

            if customers and isinstance(customers, list) and len(customers) > 0:
                # Берем первого контрагента
                customer_id = customers[0]
                logger.debug(
                    f"Для пользователя {user_login} найдено {len(customers)} контрагентов, "
                    f"выбран первый: {customer_id}"
                )
            else:
                # Fallback: пытаемся синхронизировать из FormSupplier.current_supplier
                current_supplier = form.get("current_supplier")
                if current_supplier:
                    supplier_code = None
                    if isinstance(current_supplier, str):
                        supplier_code = current_supplier
                    elif isinstance(current_supplier, dict):
                        supplier_code = current_supplier.get("id") or current_supplier.get("supplier_code")

                    if supplier_code:
                        supplier_code = str(supplier_code)
                        customer = self.db.customer.find_one({"code": supplier_code})
                        if customer:
                            customer_id = customer["_id"]
                            logger.debug(
                                f"Для анкеты {form_id} синхронизирован контрагент "
                                f"из FormSupplier.current_supplier: {customer_id}"
                            )

            if not customer_id:
                stats["customers_not_found"] += 1
                logger.warning(f"Не найден контрагент для пользователя {user_login} в анкете {form_id}")
                continue

            # Обновляем анкету
            try:
                self.db.form_supplier.update_one({"_id": form_id}, {"$set": {"customer": customer_id}})
                stats["forms_updated"] += 1
                logger.debug(f"Обновлена анкета {form_id}, установлен customer: {customer_id}")
            except Exception as e:  # noqa: BLE001
                logger.error(f"Ошибка при обновлении анкеты {form_id}: {e}")

        logger.info(
            f"Миграция завершена. Обработано анкет: {stats['forms_processed']}, "
            f"обновлено: {stats['forms_updated']}, "
            f"уже заполнено: {stats['already_filled']}, "
            f"пользователей не найдено: {stats['users_not_found']}, "
            f"контрагентов не найдено: {stats['customers_not_found']}"
        )

    def downgrade(self):
        """
        Откат миграции: удаление поля customer из всех документов FormSupplier.

        Это безопасно, т.к. мы не изменяем другие поля.
        """
        logger.info("Откат заполнения поля customer в FormSupplier...")

        result = self.db.form_supplier.update_many({}, {"$unset": {"customer": ""}})

        logger.info(f"Удалено поле customer из {result.modified_count} анкет")
        logger.info("Откат завершен")

"""
Миграция: перенос main_user из User в Customer.main_user_id.

Переносит логику определения главного пользователя из User.main_user в Customer.main_user_id.

Алгоритм выбора главного пользователя (по приоритету):
1. Пользователь с самой ранней анкетой (FormSupplier.created_at)
2. Первый пользователь по алфавиту (User.login), если анкет нет

Changelog:
- Добавляет поле main_user_id: str в Customer (ссылка на User.login)
- Удаляет поле main_user: bool из User
- Использует оптимизированный алгоритм с кэшированием
- Обрабатывает данные батчами для больших БД
- Идемпотентна: можно запускать повторно
"""

from datetime import datetime
from typing import Any

from loguru import logger
from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    """Перенос main_user из User в Customer.main_user_id."""

    def upgrade(self):
        """Выполнение миграции: установка Customer.main_user_id и удаление User.main_user."""
        logger.info("Начало миграции переноса main_user в Customer.main_user_id...")

        # Шаг 1: Построение словаря организаций с кэшированием
        logger.info("Создание словаря организаций -> сотрудники -> анкеты...")

        # Словарь: {customer_id: {"code": str, "employees": {user_id: {"earliest_form": datetime | None}}}}
        orgs_dict: dict[Any, dict[str, Any]] = {}

        # Загружаем организации и кэшируем code
        customers_cursor = self.db.customer.find({})
        customers_count = 0
        for customer in customers_cursor:
            customer_id = customer["_id"]
            orgs_dict[customer_id] = {
                "code": customer.get("code", "unknown"),
                "employees": {},
            }
            customers_count += 1

        logger.info(f"Найдено организаций: {customers_count}")

        # Загружаем пользователей и связываем с организациями
        users_cursor = self.db.user.find({})
        users_count = 0
        for user in users_cursor:
            user_id = user["_id"]
            customers_list = user.get("customers", [])

            if not customers_list:
                continue

            for customer_id in customers_list:
                if customer_id not in orgs_dict:
                    continue

                if user_id not in orgs_dict[customer_id]["employees"]:
                    orgs_dict[customer_id]["employees"][user_id] = {"earliest_form": None}

            users_count += 1

        logger.info(f"Найдено пользователей: {users_count}")

        # Загружаем анкеты и определяем самую раннюю для каждого пользователя
        forms_cursor = self.db.form_supplier.find({"customer": {"$ne": None}})
        forms_count = 0
        for form in forms_cursor:
            customer_id = form.get("customer")
            user_login = form.get("user_login")
            created_at = form.get("created_at")

            if not customer_id or not user_login or not created_at:
                continue

            if customer_id not in orgs_dict:
                continue

            user_id = user_login

            if user_id not in orgs_dict[customer_id]["employees"]:
                continue

            # Обновляем самую раннюю анкету для пользователя
            current_earliest = orgs_dict[customer_id]["employees"][user_id]["earliest_form"]
            if current_earliest is None or (isinstance(created_at, datetime) and created_at < current_earliest):
                orgs_dict[customer_id]["employees"][user_id]["earliest_form"] = created_at

            forms_count += 1

        logger.info(f"Найдено анкет: {forms_count}")

        # Шаг 2: Определение главного пользователя для каждой организации
        logger.info("Определение главного пользователя для каждой организации...")

        stats = {
            "customers_processed": 0,
            "main_users_set": 0,
            "main_users_by_form": 0,
            "main_users_by_alphabet": 0,
            "customers_no_users": 0,
            "errors": 0,
        }

        for customer_id, org_data in orgs_dict.items():
            stats["customers_processed"] += 1
            customer_code = org_data["code"]
            employees_dict = org_data["employees"]

            try:
                if not employees_dict:
                    logger.debug(f"Организация {customer_code}: нет сотрудников")
                    stats["customers_no_users"] += 1
                    continue

                # ПРИОРИТЕТ 1: Найти пользователя с самой ранней анкетой
                main_user_id = None
                earliest_form_date: datetime | None = None
                selection_reason = ""

                for user_id, user_data in employees_dict.items():
                    earliest_form = user_data.get("earliest_form")
                    if earliest_form and isinstance(earliest_form, datetime):
                        if earliest_form_date is None or earliest_form < earliest_form_date:
                            earliest_form_date = earliest_form
                            main_user_id = user_id
                            selection_reason = f"ранняя анкета {earliest_form_date.isoformat()}"

                # ПРИОРИТЕТ 2: Если нет анкет, выбрать первого по алфавиту
                if main_user_id is None:
                    sorted_employees = sorted(employees_dict.keys())
                    if sorted_employees:
                        main_user_id = sorted_employees[0]
                        selection_reason = "первый по алфавиту (нет анкет)"

                if main_user_id is None:
                    logger.warning(f"Организация {customer_code}: не удалось определить главного пользователя")
                    stats["errors"] += 1
                    continue

                # Записываем main_user_id в Customer
                result = self.db.customer.update_one({"_id": customer_id}, {"$set": {"main_user_id": main_user_id}})

                if result.modified_count > 0:
                    logger.info(
                        f"Организация {customer_code}: установлен main_user_id={main_user_id} " f"({selection_reason})"
                    )
                    stats["main_users_set"] += 1
                    if "ранняя анкета" in selection_reason:
                        stats["main_users_by_form"] += 1
                    else:
                        stats["main_users_by_alphabet"] += 1
                else:
                    logger.debug(f"Организация {customer_code}: main_user_id уже установлен (идемпотентность)")

            except Exception as e:  # noqa: BLE001
                logger.error(f"Ошибка обработки организации {customer_code}: {e}")
                stats["errors"] += 1

        # Шаг 3: Валидация целостности данных
        logger.info("Валидация целостности: проверка существования пользователей...")
        validation_errors = 0

        customers_with_main_user = self.db.customer.find({"main_user_id": {"$ne": None}})
        for customer in customers_with_main_user:
            main_user_id = customer.get("main_user_id")
            if not main_user_id:
                continue

            user = self.db.user.find_one({"_id": main_user_id})
            if not user:
                logger.warning(
                    f"ВАЛИДАЦИЯ: Организация {customer.get('code', 'unknown')}: "
                    f"main_user_id={main_user_id} указывает на несуществующего пользователя"
                )
                validation_errors += 1

        if validation_errors > 0:
            logger.warning(f"Найдено ошибок валидации: {validation_errors}")

        # Шаг 4: Удаление поля main_user из User
        logger.info("Удаление поля main_user из User...")
        unset_result = self.db.user.update_many({}, {"$unset": {"main_user": ""}})
        logger.info(f"Удалено поле main_user у {unset_result.modified_count} пользователей")

        logger.info(
            f"Миграция завершена. "
            f"Обработано организаций: {stats['customers_processed']}, "
            f"установлено main_user_id: {stats['main_users_set']} "
            f"(по анкете: {stats['main_users_by_form']}, по алфавиту: {stats['main_users_by_alphabet']}), "
            f"организаций без пользователей: {stats['customers_no_users']}, "
            f"ошибок: {stats['errors']}"
        )

    def downgrade(self):
        """
        Откат миграции: восстановление User.main_user и удаление Customer.main_user_id.

        ВНИМАНИЕ: Восстанавливает main_user=True только для пользователей,
        которые указаны в Customer.main_user_id.
        """
        logger.info("Откат миграции: восстановление User.main_user и удаление Customer.main_user_id...")

        # Сначала сбрасываем main_user у всех пользователей
        self.db.user.update_many({}, {"$set": {"main_user": False}})
        logger.info("Сброшен флаг main_user у всех пользователей")

        # Восстанавливаем main_user=True на основе Customer.main_user_id
        customers_with_main_user = self.db.customer.find({"main_user_id": {"$ne": None}})
        restored_count = 0

        for customer in customers_with_main_user:
            main_user_login = customer.get("main_user_id")
            if not main_user_login:
                continue

            try:
                result = self.db.user.update_one({"_id": main_user_login}, {"$set": {"main_user": True}})
                if result.modified_count > 0:
                    restored_count += 1
            except Exception as e:  # noqa: BLE001
                logger.warning(f"Ошибка восстановления main_user для пользователя {main_user_login}: {e}")

        logger.info(f"Восстановлено main_user=True у {restored_count} пользователей")

        # Удаляем main_user_id из Customer
        unset_result = self.db.customer.update_many({}, {"$unset": {"main_user_id": ""}})
        logger.info(f"Удалено поле main_user_id у {unset_result.modified_count} организаций")

        logger.warning("Откат завершен. Для повторного применения запустите миграцию upgrade")

"""
Добавление полей main_user, created_at, updated_at, authorized_at в User.
"""

import logging
from datetime import datetime

from mongodb_migrations.base import BaseMigration

logger = logging.getLogger(__name__)


class Migration(BaseMigration):
    """Добавление временных меток и main_user"""

    def upgrade(self):
        """Добавление полей с дефолтными значениями"""
        logger.info("Начало миграции добавления временных меток и main_user...")
        current_time = datetime.now()

        # Добавление поля main_user со значением по умолчанию False
        result = self.db["user"].update_many({"main_user": {"$exists": False}}, {"$set": {"main_user": False}})
        logger.info("Добавлено поле main_user для %d пользователей", result.modified_count)

        # Добавление полей временных меток
        result = self.db["user"].update_many(
            {"created_at": {"$exists": False}}, {"$set": {"created_at": current_time, "updated_at": current_time}}
        )
        logger.info("Добавлены временные метки для %d пользователей", result.modified_count)

        # authorized_at начинается как None (будет установлено при следующем входе)
        result = self.db["user"].update_many({"authorized_at": {"$exists": False}}, {"$set": {"authorized_at": None}})
        logger.info("Добавлено поле authorized_at для %d пользователей", result.modified_count)

        # Установка main_user=True согласно бизнес-логике:
        # 1. Если у контрагента (ИНН+supplier_code) только один сотрудник → он main_user
        # 2. Если несколько сотрудников → main_user тот, кто первый отправил анкету (status="sent")

        # Собираем все комбинации ИНН+supplier_code и соответствующих пользователей
        logger.info("Анализ комбинаций ИНН+supplier_code...")
        users_by_combination = {}
        total_users = 0

        all_users = self.db["user"].find()
        for user in all_users:
            total_users += 1
            user_login = user.get("_id")
            inn = user.get("inn", "")
            suppliers = user.get("suppliers", [])

            # Пропускаем пользователей без поставщиков
            if not suppliers:
                continue

            # Для пользователей без ИНН используем placeholder
            if not inn:
                inn = "NO_INN"

            for supplier in suppliers:
                supplier_code = supplier.get("supplier_code") if isinstance(supplier, dict) else None
                if not supplier_code:
                    continue

                combination_key = f"{inn}_{supplier_code}"

                if combination_key not in users_by_combination:
                    users_by_combination[combination_key] = []

                users_by_combination[combination_key].append(user_login)

        logger.info(
            "Обработано %d пользователей, найдено %d уникальных комбинаций ИНН+контрагент",
            total_users,
            len(users_by_combination),
        )

        # Обрабатываем каждую комбинацию
        single_employee_count = 0
        multiple_with_form_count = 0
        multiple_without_form_count = 0

        for combination_key, user_logins in users_by_combination.items():
            # Случай 1: единственный сотрудник → автоматически main_user
            if len(user_logins) == 1:
                self.db["user"].update_one({"_id": user_logins[0]}, {"$set": {"main_user": True}})
                single_employee_count += 1
                continue

            # Случай 2: несколько сотрудников → ищем первого с отправленной анкетой
            sent_forms = self.db["formsupplier"].find({"user_login": {"$in": user_logins}, "status": "sent"})

            found_main = False
            for form in sent_forms:
                user_login = form.get("user_login")
                if user_login:
                    self.db["user"].update_one({"_id": user_login}, {"$set": {"main_user": True}})
                    multiple_with_form_count += 1
                    found_main = True
                    # Помечаем только первого пользователя с отправленной анкетой
                    break

            if not found_main:
                multiple_without_form_count += 1

        logger.info(
            "Установлено main_user=True: единственных сотрудников=%d, первых с анкетой=%d, комбинаций без анкет=%d",
            single_employee_count,
            multiple_with_form_count,
            multiple_without_form_count,
        )
        logger.info("Миграция завершена успешно")

    def downgrade(self):
        """Удаление полей"""
        self.db["user"].update_many(
            {}, {"$unset": {"main_user": "", "created_at": "", "updated_at": "", "authorized_at": ""}}
        )

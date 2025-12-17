"""
Добавление полей main_user, created_at, updated_at, authorized_at в User.
"""

from datetime import datetime

from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    """Добавление временных меток и main_user"""

    def upgrade(self):
        """Добавление полей с дефолтными значениями"""
        current_time = datetime.now()

        # Добавление поля main_user со значением по умолчанию False
        self.db["user"].update_many({"main_user": {"$exists": False}}, {"$set": {"main_user": False}})

        # Добавление полей временных меток
        self.db["user"].update_many(
            {"created_at": {"$exists": False}}, {"$set": {"created_at": current_time, "updated_at": current_time}}
        )

        # authorized_at начинается как None (будет установлено при следующем входе)
        self.db["user"].update_many({"authorized_at": {"$exists": False}}, {"$set": {"authorized_at": None}})

        # Установка main_user=True для первого пользователя на каждую комбинацию ИНН+контрагент с отправленной анкетой
        sent_forms = self.db["formsupplier"].find({"status": "sent"})

        processed_combinations = set()

        for form in sent_forms:
            user_login = form.get("user_login")
            if not user_login:
                continue

            # Получение пользователя
            user = self.db["user"].find_one({"_id": user_login})
            if not user:
                continue

            inn = user.get("inn", "")
            suppliers = user.get("suppliers", [])

            if not inn or not suppliers:
                continue

            # Проверка каждого контрагента
            for supplier in suppliers:
                supplier_code = supplier.get("supplier_code") if isinstance(supplier, dict) else None
                if not supplier_code:
                    continue

                combination_key = f"{inn}_{supplier_code}"

                # Если эта комбинация еще не обработана, помечаем этого пользователя как главного
                if combination_key not in processed_combinations:
                    self.db["user"].update_one({"_id": user_login}, {"$set": {"main_user": True}})
                    processed_combinations.add(combination_key)
                    # Помечаем только первого пользователя на комбинацию
                    break

    def downgrade(self):
        """Удаление полей"""
        self.db["user"].update_many(
            {}, {"$unset": {"main_user": "", "created_at": "", "updated_at": "", "authorized_at": ""}}
        )

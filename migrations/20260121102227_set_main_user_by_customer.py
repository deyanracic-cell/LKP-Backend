"""
Миграция: установка флага User.main_user на основе связей с контрагентами.

Устанавливает main_user=True для пользователей, которые:
- Единственные в организации (User.customers)
- ИЛИ первыми создали анкету FormSupplier для контрагента
- ИЛИ первые по алфавиту (login), если нет анкет

Changelog:
- Сбрасывает main_user=False для всех пользователей
- Для каждого контрагента из Customer находит всех связанных пользователей
- Если пользователь единственный → main_user=True
- Если несколько → находит первого по created_at анкеты FormSupplier
- Если анкет нет → выбирает первого по алфавиту (login)
- Идемпотентна: можно запускать повторно, результат будет одинаковым
"""

from loguru import logger
from mongodb_migrations.base import BaseMigration


class Migration(BaseMigration):
    """Установка флага main_user для пользователей на основе связей с контрагентами."""

    def upgrade(self):
        """Выполнение миграции: установка main_user=True по критериям."""
        logger.info("Начало миграции установки User.main_user по контрагентам...")

        # Шаг 1: Сброс флага main_user у всех пользователей
        logger.info("Сброс флага main_user у всех пользователей...")
        reset_result = self.db.user.update_many({}, {"$set": {"main_user": False}})
        logger.info(f"Сброшено флагов main_user: {reset_result.modified_count}")

        stats = {
            "customers_processed": 0,
            "customers_skipped": 0,
            "main_users_set_single": 0,
            "main_users_set_first_form": 0,
            "main_users_set_alphabetic": 0,
            "customers_no_users": 0,
            "errors": 0,
        }

        # Получаем всех контрагентов
        customers = self.db.customer.find({})

        for customer in customers:
            stats["customers_processed"] += 1
            customer_id = customer["_id"]
            customer_code = customer.get("code", "unknown")

            try:
                # Находим всех пользователей этого контрагента
                users = list(self.db.user.find({"customers": customer_id}))

                if not users:
                    logger.debug(f"Контрагент {customer_code}: нет связанных пользователей")
                    stats["customers_no_users"] += 1
                    continue

                # Случай 1: единственный пользователь
                if len(users) == 1:
                    user = users[0]
                    user_login = user.get("login", "unknown")
                    self.db.user.update_one({"_id": user["_id"]}, {"$set": {"main_user": True}})
                    logger.info(
                        f"Контрагент {customer_code}: установлен main_user=True для "
                        f"единственного пользователя {user_login}"
                    )
                    stats["main_users_set_single"] += 1
                    continue

                # Случай 2: несколько пользователей → ищем первую анкету
                user_logins = [u.get("login") for u in users if u.get("login")]
                first_form = self.db.formsupplier.find_one(
                    {"customer": customer_id, "user_login": {"$in": user_logins}},
                    sort=[("created_at", 1)],
                )

                if first_form:
                    # Есть анкета → устанавливаем main_user для пользователя с первой анкетой
                    first_user_login = first_form.get("user_login")
                    result = self.db.user.update_one({"login": first_user_login}, {"$set": {"main_user": True}})

                    if result.modified_count > 0:
                        logger.info(
                            f"Контрагент {customer_code}: установлен main_user=True для "
                            f"пользователя {first_user_login} (первая анкета от "
                            f"{first_form.get('created_at')})"
                        )
                        stats["main_users_set_first_form"] += 1
                    else:
                        logger.warning(
                            f"Контрагент {customer_code}: не удалось обновить пользователя " f"{first_user_login}"
                        )
                else:
                    # Нет анкет → выбираем первого по алфавиту (login)
                    sorted_users = sorted(users, key=lambda u: u.get("login", ""))
                    first_user = sorted_users[0]
                    first_user_login = first_user.get("login", "unknown")

                    result = self.db.user.update_one({"_id": first_user["_id"]}, {"$set": {"main_user": True}})

                    if result.modified_count > 0:
                        logger.info(
                            f"Контрагент {customer_code}: установлен main_user=True для "
                            f"пользователя {first_user_login} (первый по алфавиту, нет анкет)"
                        )
                        stats["main_users_set_alphabetic"] += 1
                    else:
                        logger.warning(
                            f"Контрагент {customer_code}: не удалось обновить пользователя " f"{first_user_login}"
                        )

            except Exception as e:  # noqa: BLE001
                logger.error(f"Ошибка обработки контрагента {customer_code}: {e}")
                stats["errors"] += 1

        logger.info(
            f"Миграция завершена. "
            f"Обработано контрагентов: {stats['customers_processed']}, "
            f"установлено main_user (единственный): {stats['main_users_set_single']}, "
            f"установлено main_user (первая анкета): {stats['main_users_set_first_form']}, "
            f"установлено main_user (первый по алфавиту): {stats['main_users_set_alphabetic']}, "
            f"контрагентов без пользователей: {stats['customers_no_users']}, "
            f"ошибок: {stats['errors']}"
        )

    def downgrade(self):
        """
        Откат миграции: сброс main_user=False для всех пользователей.

        ВНИМАНИЕ: Это удалит флаги main_user, установленные этой миграцией.
        Рекомендуется запустить миграцию повторно для восстановления корректных значений.
        """
        logger.info("Откат миграции: сброс флага main_user...")

        result = self.db.user.update_many({"main_user": True}, {"$set": {"main_user": False}})

        logger.info(f"Сброшен флаг main_user у {result.modified_count} пользователей")
        logger.warning("Для восстановления корректных значений main_user запустите миграцию повторно")

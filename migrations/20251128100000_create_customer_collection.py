"""
Миграция: Создание коллекции customer и заполнение из User.suppliers.

Данная миграция создает нормализованную коллекцию Customer (контрагенты)
для замены денормализованных данных поставщиков, разбросанных по User.suppliers.

Changelog:
- Создает коллекцию 'customer'
- Создает уникальный индекс по полю 'code'
- Создает индекс по полю 'inn' для быстрого поиска
- Извлекает уникальных поставщиков из всех User.suppliers
- Обогащает данные из FormSupplier.first_step (inn, kpp, address)
- Создает документы Customer с максимально полными данными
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
            f"Миграция завершена. "
            f"Обработано {stats['users_processed']} пользователей, "
            f"найдено {stats['unique_suppliers']} уникальных поставщиков, "
            f"обогащено из FormSupplier: всего {stats.get('enriched_from_forms', 0)} "
            f"(через user_login={stats.get('enriched_via_user', 0)}, "
            f"через названия={stats.get('enriched_via_name', 0)}), "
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

        # Шаг 3.5: Обогащение данных из FormSupplier (inn, kpp, address)
        enriched_stats = self._enrich_from_forms(unique_suppliers)
        stats.update(enriched_stats)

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

    def _normalize_name(self, name: str) -> str:
        """
        Нормализует название компании для сравнения.

        Parameters
        ----------
        name : str
            Исходное название

        Returns
        -------
        str
            Нормализованное название
        """
        import re

        if not name:
            return ""

        # Убираем организационно-правовые формы
        name = re.sub(
            r"\b(ООО|ОАО|ЗАО|ПАО|АО|ИП|Общество с ограниченной ответственностью|"
            r"ОБЩЕСТВО С ОГРАНИЧЕННОЙ ОТВЕТСТВЕННОСТЬЮ|Индивидуальный предприниматель)\b",
            "",
            name,
            flags=re.IGNORECASE,
        )
        # Убираем кавычки, скобки и спецсимволы
        name = re.sub(r'["\'\(\)\-\.\,]', " ", name)
        # Убираем "быв", "бывший" и т.д.
        name = re.sub(r"\b(быв|бывший|бывшая|бывшее)\b", "", name, flags=re.IGNORECASE)
        # Множественные пробелы в один
        name = re.sub(r"\s+", " ", name)
        return name.strip().lower()

    def _extract_keywords(self, name: str) -> set:
        """
        Извлекает ключевые слова из названия (длиннее 3 символов).

        Parameters
        ----------
        name : str
            Название компании

        Returns
        -------
        set
            Множество ключевых слов
        """
        # Стоп-слова (слишком общие для точного сопоставления)
        stopwords = {"трейд", "групп", "компания", "торг", "продукт", "магазин", "центр"}

        words = self._normalize_name(name).split()
        # Берем слова длиннее 3 символов, исключая стоп-слова
        keywords = set(w for w in words if len(w) > 3 and w not in stopwords)
        return keywords

    def _enrich_from_forms(self, unique_suppliers: dict) -> dict:
        """
        Обогащение данных контрагентов из FormSupplier.

        Использует две стратегии:
        1. Поиск через User.suppliers → FormSupplier.user_login (почти не работает)
        2. Поиск по совпадению ключевых слов в названиях компаний (основной метод)

        Parameters
        ----------
        unique_suppliers : dict
            Словарь контрагентов {code: {name, inn, kpp, address, user_logins}}

        Returns
        -------
        dict
            Статистика обогащения
        """
        enriched_via_user = 0
        enriched_via_name = 0
        not_found = 0

        logger.info(f"Начало обогащения данных из FormSupplier для {len(unique_suppliers)} контрагентов...")

        # СТРАТЕГИЯ 1: Через user_login (старая логика, почти не работает, но оставляем)
        logger.info("Стратегия 1: Поиск через User.suppliers → FormSupplier.user_login...")

        for code, customer_data in unique_suppliers.items():
            user_logins = list(customer_data.get("user_logins", []))

            if not user_logins:
                continue

            # Ищем анкеты этих пользователей
            form = self.db.form_supplier.find_one(
                {
                    "user_login": {"$in": user_logins},
                    "first_step": {"$exists": True},
                    "status": "2",  # Приоритет отправленным
                },
                sort=[("sent_at", -1)],
            )

            if not form:
                # Берем любую анкету с данными
                form = self.db.form_supplier.find_one(
                    {
                        "user_login": {"$in": user_logins},
                        "first_step": {"$exists": True},
                    },
                    sort=[("created_at", -1)],
                )

            if form and form.get("first_step"):
                first_step = form["first_step"]
                inn = first_step.get("inn")
                kpp = first_step.get("kpp")
                jur_addr = first_step.get("jur_addr")

                if inn or kpp or jur_addr:
                    if inn:
                        customer_data["inn"] = str(inn).strip()
                    if kpp:
                        customer_data["kpp"] = str(kpp).strip()
                    if jur_addr:
                        customer_data["address"] = str(jur_addr).strip()

                    enriched_via_user += 1
                    customer_data["_enriched"] = True  # Помечаем как обогащенный

        logger.info(f"Стратегия 1: обогащено {enriched_via_user} контрагентов")

        # СТРАТЕГИЯ 2: По совпадению названий (основной метод)
        logger.info("Стратегия 2: Поиск по ключевым словам в названиях...")

        # Получаем ВСЕ анкеты с заполненными данными
        forms = list(
            self.db.form_supplier.find(
                {"first_step.inn": {"$exists": True, "$ne": None}},
                {
                    "first_step.inn": 1,
                    "first_step.kpp": 1,
                    "first_step.short_name": 1,
                    "first_step.full_name": 1,
                    "first_step.jur_addr": 1,
                },
            )
        )

        logger.info(f"Найдено {len(forms)} анкет с ИНН для анализа")

        # Для каждой анкеты ищем подходящих контрагентов
        for form in forms:
            fs = form["first_step"]
            form_short = fs.get("short_name", "")
            form_full = fs.get("full_name", "")
            inn = fs.get("inn")
            kpp = fs.get("kpp")
            jur_addr = fs.get("jur_addr")

            # Извлекаем ключевые слова из названий анкеты
            keywords_short = self._extract_keywords(form_short)
            keywords_full = self._extract_keywords(form_full)
            all_keywords = keywords_short | keywords_full

            if not all_keywords or not inn:
                continue

            # Ищем контрагентов с совпадающими ключевыми словами
            for code, customer_data in unique_suppliers.items():
                # Пропускаем уже обогащенных
                if customer_data.get("_enriched"):
                    continue

                customer_keywords = self._extract_keywords(customer_data["name"])
                common = all_keywords & customer_keywords

                # Критерий совпадения: минимум 2 общих ключевых слова
                # ИЛИ 1 слово, но длинное (>6 символов) и уникальное
                is_match = False
                if len(common) >= 2:
                    is_match = True
                elif len(common) == 1:
                    word = list(common)[0]
                    if len(word) > 6:  # Длинное уникальное слово
                        is_match = True

                if is_match:
                    # Обогащаем данные контрагента
                    if inn:
                        customer_data["inn"] = str(inn).strip()
                    if kpp:
                        customer_data["kpp"] = str(kpp).strip()
                    if jur_addr:
                        customer_data["address"] = str(jur_addr).strip()

                    customer_data["_enriched"] = True
                    enriched_via_name += 1

                    logger.debug(
                        f"Обогащен {code} по названию: "
                        f"форма='{form_short or form_full}', "
                        f"customer='{customer_data['name']}', "
                        f"общие слова={sorted(common)}"
                    )
                    # Одна анкета может обогатить только одного контрагента
                    break

        logger.info(f"Стратегия 2: обогащено {enriched_via_name} контрагентов")

        # Подсчитываем не найденных
        not_found = sum(1 for c in unique_suppliers.values() if not c.get("_enriched"))
        enriched_total = enriched_via_user + enriched_via_name

        # Убираем служебное поле
        for customer_data in unique_suppliers.values():
            customer_data.pop("_enriched", None)

        logger.info(
            f"Обогащение завершено: "
            f"через user_login={enriched_via_user}, "
            f"через названия={enriched_via_name}, "
            f"всего={enriched_total}, "
            f"не найдено={not_found}, "
            f"покрытие={enriched_total}/{len(unique_suppliers)} "
            f"({enriched_total*100//len(unique_suppliers) if unique_suppliers else 0}%)"
        )

        return {
            "enriched_from_forms": enriched_total,
            "enriched_via_user": enriched_via_user,
            "enriched_via_name": enriched_via_name,
            "not_found_in_forms": not_found,
        }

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

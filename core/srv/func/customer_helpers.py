"""
Вспомогательные утилиты для работы с моделью Customer и данными поставщиков.

Предоставляет обратно совместимые функции, которые работают как с новым подходом
на основе Customer, так и с устаревшим списком suppliers.
"""

import logging
from typing import List

from odmantic import ObjectId

from core.api.apps.auth.models import User
from core.api.apps.customer.models import Customer
from core.srv.db.mongodb import engine

logger = logging.getLogger(__name__)


async def get_user_customer_codes(user: User) -> List[str]:
    """Получить список кодов поставщиков пользователя из customers или suppliers (fallback)."""
    codes: List[str] = []

    # Сначала пробуем новый подход - загрузка из customers
    if user.customers and len(user.customers) > 0:
        try:
            # Загружаем все объекты Customer по ObjectId
            customers = await engine.find(Customer, Customer.id.in_(user.customers))
            codes = [customer.code for customer in customers]
            logger.debug(
                f"Загружено {len(codes)} кодов контрагентов из коллекции Customer для пользователя {user.login}"
            )
        except Exception as e:
            logger.warning(f"Не удалось загрузить customers для пользователя {user.login}: {e}. Переход на suppliers.")

    # TODO: Удалить в Release 2.2.37
    # Устаревшее поле: suppliers для обратной совместимости, будет удалено в Release 2.2.37
    if not codes and user.suppliers:
        for sup in user.suppliers:
            code = dict(sup).get("supplier_code") or dict(sup).get("id")
            if code:
                codes.append(str(code))
        logger.debug(f"Загружено {len(codes)} кодов из устаревшего поля suppliers для пользователя {user.login}")

    return codes


async def validate_user_has_customer(user: User, supplier_id: str) -> bool:
    """Проверить доступ пользователя к указанному поставщику."""
    user_codes = await get_user_customer_codes(user)

    if not user_codes:
        raise ValueError(f"User {user.login} has no suppliers/customers assigned")

    return supplier_id in user_codes


async def sync_supplier_dict_to_customer(supplier_dict: dict) -> ObjectId:
    """Синхронизировать данные поставщика в коллекцию Customer. Возвращает ObjectId."""
    # Извлекаем код (поддержка обоих полей "id" и "supplier_code")
    code = supplier_dict.get("supplier_code") or supplier_dict.get("id")
    if not code:
        raise ValueError(f"Словарь supplier должен содержать 'supplier_code' или 'id': {supplier_dict}")

    code = str(code)

    # Извлекаем название (поддержка обоих полей "value" и "name")
    name = supplier_dict.get("value") or supplier_dict.get("name")
    if not name:
        # Fallback на общее название, если не предоставлено
        name = f"Контрагент {code}"
        logger.warning(f"У поставщика {code} нет названия, используем общее: {name}")

    # Ищем или создаем Customer
    customer = await engine.find_one(Customer, Customer.code == code)

    if not customer:
        # Создаем нового Customer
        customer = Customer(
            code=code,
            name=name,
            inn=supplier_dict.get("inn"),
            kpp=supplier_dict.get("kpp"),
            address=supplier_dict.get("address"),
        )
        await engine.save(customer)
        logger.info(f"Создан новый Customer: code={code}, name={name}")
    else:
        # Обновляем название, если изменилось (опционально, можно удалить если неизменяемое)
        if customer.name != name:
            logger.debug(f"Обновление названия Customer: {customer.name} -> {name}")
            customer.name = name
            await engine.save(customer)

    return customer.id


async def sync_suppliers_list_to_customers(user: User, suppliers_data: list) -> None:
    """Синхронизировать список поставщиков из 1С в поле User.customers."""
    if not user.customers:
        user.customers = []

    for supplier_dict in suppliers_data:
        try:
            customer_id = await sync_supplier_dict_to_customer(supplier_dict)

            # Добавляем в customers, если еще нет
            if customer_id not in user.customers:
                user.customers.append(customer_id)
                logger.debug(f"Добавлен customer {customer_id} пользователю {user.login}")
        except ValueError as e:
            logger.error(f"Не удалось синхронизировать supplier для пользователя {user.login}: {e}")
            continue


async def sync_current_supplier_to_current_customer(user: User, current_supplier_dict: dict) -> None:
    """Синхронизировать текущего поставщика в поле User.current_customer."""
    try:
        customer_id = await sync_supplier_dict_to_customer(current_supplier_dict)
        user.current_customer = customer_id
        logger.debug(f"Установлен current_customer для пользователя {user.login}: {customer_id}")
    except ValueError as e:
        logger.error(f"Не удалось синхронизировать current_supplier для пользователя {user.login}: {e}")


async def get_current_customer_code(user: User) -> str | None:
    """Получить код текущего контрагента с fallback на current_supplier."""
    # Приоритет: current_customer
    if user.current_customer:
        try:
            customer = await engine.find_one(Customer, Customer.id == user.current_customer)
            if customer:
                logger.debug(
                    f"Получен код текущего контрагента из Customer для пользователя {user.login}: {customer.code}"
                )
                return customer.code
        except Exception as e:
            logger.warning(f"Не удалось загрузить current_customer для пользователя {user.login}: {e}")

    # Fallback: current_supplier (устаревшее поле)
    if user.current_supplier:
        if isinstance(user.current_supplier, dict):
            code = user.current_supplier.get("id") or user.current_supplier.get("supplier_code")
            if code:
                logger.debug(f"Получен код из устаревшего поля current_supplier для пользователя {user.login}: {code}")
                return str(code)
        elif isinstance(user.current_supplier, str):
            logger.debug(f"Получен код из current_supplier (str) для пользователя {user.login}")
            return user.current_supplier

    return None

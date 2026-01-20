"""
Общие фикстуры для тестов с Customer.

Предоставляет хелперы для создания Customer и связывания их с User в тестах.
"""

import pytest

from core.api.apps.auth.models import User
from core.api.apps.customer.models import Customer
from core.srv.db.mongodb import engine


@pytest.fixture
async def create_customer():
    """Фикстура-фабрика для создания Customer в тестах."""

    async def _create(code: str, name: str = None, inn: str = None, kpp: str = None, address: str = None) -> Customer:
        """Создать Customer с заданными параметрами."""
        customer = Customer(
            code=code,
            name=name or f"Контрагент {code}",
            inn=inn,
            kpp=kpp,
            address=address,
        )
        await engine.save(customer)
        return customer

    return _create


@pytest.fixture
async def link_customer_to_user(create_customer):
    """Фикстура для связывания Customer с User (создает Customer и добавляет в User.customers)."""

    async def _link(user: User, supplier_code: str, set_as_current: bool = False) -> Customer:
        """
        Создать Customer и связать с пользователем.

        Args:
            user: Пользователь
            supplier_code: Код контрагента
            set_as_current: Установить как текущий контрагент
        """
        customer = await create_customer(code=supplier_code, name=f"Контрагент {supplier_code}")

        if not user.customers:
            user.customers = []

        if customer.id not in user.customers:
            user.customers.append(customer.id)

        if set_as_current:
            user.current_customer = customer.id

        await engine.save(user)
        return customer

    return _link


@pytest.fixture
async def user_with_customers(create_customer):
    """Фикстура для создания пользователя с несколькими Customer."""

    async def _create(login: str, supplier_codes: list[str], current_code: str = None) -> tuple[User, list[Customer]]:
        """
        Создать User со списком Customer.

        Args:
            login: Логин пользователя
            supplier_codes: Список кодов контрагентов
            current_code: Код текущего контрагента (опционально)

        Returns:
            Tuple (User, list[Customer])
        """
        # Создаем контрагентов
        customers = []
        customer_ids = []

        for code in supplier_codes:
            customer = await create_customer(code=code, name=f"Контрагент {code}")
            customers.append(customer)
            customer_ids.append(customer.id)

        # Создаем пользователя
        current_customer_id = None
        if current_code:
            current_customer = next((c for c in customers if c.code == current_code), None)
            if current_customer:
                current_customer_id = current_customer.id

        user = User(
            login=login,
            customers=customer_ids,
            current_customer=current_customer_id,
            email=f"{login}@test.com",
            name=f"Test User {login}",
        )
        await engine.save(user)

        return user, customers

    return _create

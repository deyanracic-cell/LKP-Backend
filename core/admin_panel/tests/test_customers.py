"""Тесты для админ-панели контрагентов (customers.py)

Запуск:
    python -m pytest core/admin_panel/tests/test_customers.py -v

Запуск с покрытием:
    python -m pytest core/admin_panel/tests/test_customers.py --cov=core/admin_panel \
    --cov-report=html --cov-report=term --cov-config=.coveragerc -v
"""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import Request
from odmantic import ObjectId

from core.api.apps.auth.models import User
from core.api.apps.customer.models import Customer


class TestCustomersGet:
    """Тесты для GET /admin/customers

    Запуск тестов этого класса:
    pytest core/admin_panel/tests/test_customers.py::TestCustomersGet -v
    """

    @pytest.mark.asyncio
    async def test_customers_list_loads_data(self):
        """Проверка загрузки списка контрагентов"""
        from core.admin_panel.customers import customers_get

        mock_request = MagicMock(spec=Request)
        mock_customer1 = Customer(
            id=ObjectId(),
            code="001",
            name="Контрагент 1",
            inn="1234567890",
            main_user_id="user1@test.com",
        )
        mock_customer2 = Customer(
            id=ObjectId(),
            code="002",
            name="Контрагент 2",
            main_user_id=None,
        )

        with (
            patch("core.admin_panel.customers.engine") as mock_engine,
            patch("core.admin_panel.customers.get_item_user") as mock_get_user,
            patch("core.admin_panel.customers.templates") as mock_templates,
        ):
            mock_engine.count = AsyncMock(return_value=2)
            mock_engine.find = AsyncMock(return_value=[mock_customer1, mock_customer2])
            mock_get_user.return_value = MagicMock(name="Admin User")

            await customers_get(mock_request)

            # Проверяем, что вызваны нужные методы
            mock_engine.count.assert_called_once()
            mock_engine.find.assert_called_once()

            # Проверяем контекст шаблона
            call_args = mock_templates.TemplateResponse.call_args
            context = call_args[0][1]
            assert "customers" in context
            assert len(context["customers"]) == 2
            assert context["total_customers"] == 2


class TestCustomerDetail:
    """Тесты для GET /admin/customers/{customer_id}

    Запуск тестов этого класса:
    pytest core/admin_panel/tests/test_customers.py::TestCustomerDetail -v
    """

    @pytest.mark.asyncio
    async def test_customer_detail_loads_with_main_user(self):
        """Проверка загрузки детальной информации контрагента с main_user_id"""
        from core.admin_panel.customers import customer_get

        customer_id = str(ObjectId())
        mock_request = MagicMock(spec=Request)

        mock_customer = Customer(
            id=ObjectId(customer_id),
            code="001",
            name="Контрагент 1",
            inn="1234567890",
            main_user_id="user1@test.com",
        )

        mock_user1 = User(
            login="user1@test.com",
            name="Главный пользователь",
            email="user1@test.com",
            customers=[ObjectId(customer_id)],
        )
        mock_user2 = User(
            login="user2@test.com",
            name="Обычный пользователь",
            email="user2@test.com",
            customers=[ObjectId(customer_id)],
        )

        with (
            patch("core.admin_panel.customers.engine") as mock_engine,
            patch("core.admin_panel.customers.get_item_user") as mock_get_user,
            patch("core.admin_panel.customers.templates") as mock_templates,
        ):

            async def find_one_side_effect(model, condition):
                if model == Customer:
                    return mock_customer
                return None

            async def find_side_effect(model, condition):
                if model == User:
                    return [mock_user1, mock_user2]
                return []

            mock_engine.find_one = AsyncMock(side_effect=find_one_side_effect)
            mock_engine.find = AsyncMock(side_effect=find_side_effect)
            mock_get_user.return_value = MagicMock(name="Admin User")

            await customer_get(mock_request, customer_id)

            # Проверяем контекст шаблона
            call_args = mock_templates.TemplateResponse.call_args
            context = call_args[0][1]

            assert "data" in context
            assert context["data"] == mock_customer
            assert context["data"].main_user_id == "user1@test.com"
            assert "related_users" in context
            assert len(context["related_users"]) == 2

    @pytest.mark.asyncio
    async def test_customer_detail_new_customer(self):
        """Проверка открытия формы создания нового контрагента"""
        from core.admin_panel.customers import customer_get

        mock_request = MagicMock(spec=Request)

        with (
            patch("core.admin_panel.customers.get_item_user") as mock_get_user,
            patch("core.admin_panel.customers.templates") as mock_templates,
        ):
            mock_get_user.return_value = MagicMock(name="Admin User")

            await customer_get(mock_request, "new")

            # Проверяем контекст шаблона
            call_args = mock_templates.TemplateResponse.call_args
            context = call_args[0][1]

            assert context["data"] is None
            assert context["customer_id"] == "new"
            assert context["related_users"] == []
            assert context["related_forms"] == []


class TestCustomerPost:
    """Тесты для POST /admin/customers/{customer_id}

    Запуск тестов этого класса:
    pytest core/admin_panel/tests/test_customers.py::TestCustomerPost -v
    """

    @pytest.mark.asyncio
    async def test_customer_post_saves_main_user_id(self):
        """Проверка сохранения main_user_id при обновлении контрагента"""
        from core.admin_panel.customers import customer_post

        customer_id = str(ObjectId())
        mock_request = MagicMock(spec=Request)
        mock_form = MagicMock()

        def get_form_value(key):
            return {
                "code": "001",
                "name": "Обновленный контрагент",
                "inn": "1234567890",
                "kpp": "123456789",
                "address": "Тестовый адрес",
                "main_user_id": "user1@test.com",
            }.get(key)

        mock_form.get = MagicMock(side_effect=get_form_value)
        mock_request.form = AsyncMock(return_value=mock_form)

        mock_customer = Customer(
            id=ObjectId(customer_id),
            code="001",
            name="Старое название",
            main_user_id=None,
        )

        with patch("core.admin_panel.customers.engine") as mock_engine:

            async def find_one_side_effect(model, condition):
                if model == Customer:
                    return mock_customer
                return None

            mock_engine.find_one = AsyncMock(side_effect=find_one_side_effect)
            mock_engine.save = AsyncMock()

            result = await customer_post(mock_request, customer_id)

            # Проверяем, что customer обновлен
            assert mock_customer.name == "Обновленный контрагент"
            assert mock_customer.inn == "1234567890"
            assert mock_customer.kpp == "123456789"
            assert mock_customer.address == "Тестовый адрес"
            assert mock_customer.main_user_id == "user1@test.com"

            # Проверяем, что save был вызван
            mock_engine.save.assert_called_once_with(mock_customer)

            # Проверяем результат
            assert result["resultCode"] == 0

    @pytest.mark.asyncio
    async def test_customer_post_clears_main_user_id_if_empty(self):
        """Проверка очистки main_user_id если передано пустое значение"""
        from core.admin_panel.customers import customer_post

        customer_id = str(ObjectId())
        mock_request = MagicMock(spec=Request)
        mock_form = MagicMock()

        def get_form_value(key):
            return {
                "code": "001",
                "name": "Контрагент без главного",
                "main_user_id": "",
            }.get(key)

        mock_form.get = MagicMock(side_effect=get_form_value)
        mock_request.form = AsyncMock(return_value=mock_form)

        mock_customer = Customer(
            id=ObjectId(customer_id),
            code="001",
            name="Старое название",
            main_user_id="old_user@test.com",
        )

        with patch("core.admin_panel.customers.engine") as mock_engine:

            async def find_one_side_effect(model, condition):
                if model == Customer:
                    return mock_customer
                return None

            mock_engine.find_one = AsyncMock(side_effect=find_one_side_effect)
            mock_engine.save = AsyncMock()

            await customer_post(mock_request, customer_id)

            # Проверяем, что main_user_id очищен
            assert mock_customer.main_user_id is None

            # Проверяем, что save был вызван
            mock_engine.save.assert_called_once_with(mock_customer)

    @pytest.mark.asyncio
    async def test_customer_post_creates_new_customer(self):
        """Проверка создания нового контрагента"""
        from core.admin_panel.customers import customer_post

        mock_request = MagicMock(spec=Request)
        mock_form = MagicMock()

        def get_form_value(key):
            return {
                "code": "NEW001",
                "name": "Новый контрагент",
                "inn": "9876543210",
                "main_user_id": "user1@test.com",
            }.get(key)

        mock_form.get = MagicMock(side_effect=get_form_value)
        mock_request.form = AsyncMock(return_value=mock_form)

        created_customer = None

        async def mock_save(customer):
            nonlocal created_customer
            created_customer = customer

        with patch("core.admin_panel.customers.engine") as mock_engine:

            async def find_one_side_effect(model, condition):
                # Не находим существующий контрагент
                return None

            mock_engine.find_one = AsyncMock(side_effect=find_one_side_effect)
            mock_engine.save = AsyncMock(side_effect=mock_save)

            result = await customer_post(mock_request, "new")

            # Проверяем, что save был вызван
            mock_engine.save.assert_called_once()

            # Проверяем созданный контрагент
            assert created_customer is not None
            assert created_customer.code == "NEW001"
            assert created_customer.name == "Новый контрагент"
            assert created_customer.inn == "9876543210"
            assert created_customer.main_user_id == "user1@test.com"

            # Проверяем результат
            assert result["resultCode"] == 0

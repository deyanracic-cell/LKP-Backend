"""Тесты для логики установки main_user при отправке формы supplier_form.

Запуск:
    python -m pytest core/api/apps/user_managers/tests/test_main_user_logic.py -v

Запуск с покрытием:
    python -m pytest core/api/apps/user_managers/tests/test_main_user_logic.py --cov=core --cov-report=html\
     --cov-report=term --cov-config=.coveragerc -v
"""

from datetime import datetime
from unittest.mock import AsyncMock, patch

import pytest
from odmantic import ObjectId

from core.api.apps.auth.models import User
from core.api.apps.customer.models import Customer
from core.api.apps.form_supplier.schemas.body import FormSupplierBody, FormSupplierFirstStep


class TestMainUserLogic:
    """Тесты для логики установки main_user

    Запуск:
    pytest core/api/apps/user_managers/tests/test_main_user_logic.py::TestMainUserLogic -v
    """

    @pytest.fixture
    def form_body(self):
        """Фикстура с телом формы поставщика"""
        # FormSupplierFirstStep требует много обязательных полей.
        # В продакшене эти данные приходят из формы, для тестов используем минимальный набор
        first_step = FormSupplierFirstStep(
            inn="271501288487",
            ogrn="1234567890123",
            full_name="ООО Тестовая компания",
            short_name="Тестовая",
            type="Производитель",
            okpo="12345678",
            nds=True,
            tax_way="ОСН",
            jur_addr="г. Москва, ул. Тестовая, д.1",
            office_addr="г. Москва, ул. Тестовая, д.1",
            post_addr="г. Москва, ул. Тестовая, д.1",
            main_current_account="40702810000000000000",
            correspondent_account="30101810000000000000",
            bank="ПАО Тестбанк",
            bik="044525000",
            position_manager="Генеральный директор",
            fio_manager="Иванов Иван Иванович",
            document_manager="Устава",
            fio_chief_accountant="Петрова Анна Сергеевна",
            employees=[],  # List of Employee objects
            alco_is=False,
            alco_table=[],
            wares_groups=[],
            commercial_offer="Договор поставки",
            barcode_possibility=True,
            stm=False,
            edi=False,
            personal_agree=True,
            format=["XML", "JSON"],  # List[str]
            edo=True,
        )

        body = FormSupplierBody(user_login="test@test.com", status="draft", first_step=first_step)
        return body

    @pytest.fixture
    def test_customer(self):
        """Фикстура с тестовым контрагентом"""
        customer_id = ObjectId()
        customer = Customer(
            id=customer_id,
            code="105980",
            name="ООО Тестовая",
            inn="271501288487",
        )
        object.__setattr__(customer, "id", customer_id)
        return customer

    @pytest.fixture
    def test_user(self, test_customer):
        """Фикстура с тестовым пользователем"""
        user_id = ObjectId()
        user = User(
            id=user_id,
            login="test@test.com",
            email="test@test.com",
            inn="271501288487",
            UUID="test-uuid",
            customers=[test_customer.id],  # Новый подход
            suppliers=[{"supplier_code": "105980", "value": "ООО Тестовая"}],  # Legacy
            main_user=False,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )
        object.__setattr__(user, "id", user_id)
        return user

    @pytest.mark.asyncio
    async def test_set_main_user_first_form_submission(self, form_body, test_user):
        """Тест установки main_user=True для первого пользователя, отправившего форму"""
        from core.api.apps.form_supplier.service_v1 import FormSupplierService

        # Мокируем зависимости
        client1c_mock = AsyncMock()
        corportal_mock = AsyncMock()
        dadata_mock = AsyncMock()
        diadoc_mock = AsyncMock()
        idoc_mock = AsyncMock()

        service = FormSupplierService(
            client1c_service=client1c_mock,
            corportal_service=corportal_mock,
            dadata_service=dadata_mock,
            diadoc_service=diadoc_mock,
            idoc_service=idoc_mock,
        )

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            # Мокируем find_one для получения пользователя
            mock_engine.find_one = AsyncMock(return_value=test_user)

            # Мокируем find для проверки существующих главных пользователей (нет главных)
            mock_engine.find = AsyncMock(return_value=[])

            # Мокируем save
            mock_engine.save = AsyncMock()

            # Вызываем метод
            await service._set_main_user_flag(user_login="test@test.com", body=form_body)

            # Проверяем что main_user был установлен в True
            assert test_user.main_user is True

            # Проверяем что updated_at был обновлен
            assert test_user.updated_at is not None

            # Проверяем что save был вызван
            mock_engine.save.assert_called_once_with(test_user)

    @pytest.mark.asyncio
    async def test_set_main_user_already_exists(self, form_body, test_user):
        """Тест что main_user не устанавливается если уже есть главный пользователь"""
        from core.api.apps.form_supplier.service_v1 import FormSupplierService

        # Создаем существующего главного пользователя
        existing_main_user = User(
            id=ObjectId(),
            login="existing@test.com",
            email="existing@test.com",
            inn="271501288487",
            UUID="existing-uuid",
            suppliers=[{"supplier_code": 105980, "value": "ООО Тестовая"}],
            main_user=True,
        )

        # Мокируем зависимости
        client1c_mock = AsyncMock()
        corportal_mock = AsyncMock()
        dadata_mock = AsyncMock()
        diadoc_mock = AsyncMock()
        idoc_mock = AsyncMock()

        service = FormSupplierService(
            client1c_service=client1c_mock,
            corportal_service=corportal_mock,
            dadata_service=dadata_mock,
            diadoc_service=diadoc_mock,
            idoc_service=idoc_mock,
        )

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            # Мокируем find_one для получения текущего пользователя
            mock_engine.find_one = AsyncMock(return_value=test_user)

            # Мокируем find для проверки существующих главных пользователей (есть главный)
            mock_engine.find = AsyncMock(return_value=[existing_main_user])

            # Мокируем save
            mock_engine.save = AsyncMock()

            # Вызываем метод
            await service._set_main_user_flag(user_login="test@test.com", body=form_body)

            # Проверяем что main_user остался False
            assert test_user.main_user is False

            # Проверяем что save НЕ был вызван (пользователь не изменился)
            mock_engine.save.assert_not_called()

    @pytest.mark.asyncio
    async def test_set_main_user_no_inn(self, test_user):
        """Тест что main_user не устанавливается если нет ИНН в форме"""
        from core.api.apps.form_supplier.service_v1 import FormSupplierService

        # Создаем форму без ИНН
        # FIXME-002: FormSupplierBody требует userLogin и status
        body = FormSupplierBody(
            first_step=None,
            user_login="test@test.com",
            status="draft",
        )

        # Мокируем зависимости
        client1c_mock = AsyncMock()
        corportal_mock = AsyncMock()
        dadata_mock = AsyncMock()
        diadoc_mock = AsyncMock()
        idoc_mock = AsyncMock()

        service = FormSupplierService(
            client1c_service=client1c_mock,
            corportal_service=corportal_mock,
            dadata_service=dadata_mock,
            diadoc_service=diadoc_mock,
            idoc_service=idoc_mock,
        )

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=test_user)
            mock_engine.find = AsyncMock()
            mock_engine.save = AsyncMock()

            # Вызываем метод
            await service._set_main_user_flag(user_login="test@test.com", body=body)

            # Проверяем что find НЕ был вызван (логика не выполнялась)
            mock_engine.find.assert_not_called()
            mock_engine.save.assert_not_called()

    @pytest.mark.asyncio
    async def test_set_main_user_no_suppliers(self, form_body):
        """Тест что main_user не устанавливается если у пользователя нет поставщиков"""
        from core.api.apps.form_supplier.service_v1 import FormSupplierService

        # Пользователь без поставщиков
        user_without_suppliers = User(
            id=ObjectId(),
            login="test@test.com",
            email="test@test.com",
            inn="271501288487",
            UUID="test-uuid",
            suppliers=[],  # Нет поставщиков
            main_user=False,
        )

        # Мокируем зависимости
        client1c_mock = AsyncMock()
        corportal_mock = AsyncMock()
        dadata_mock = AsyncMock()
        diadoc_mock = AsyncMock()
        idoc_mock = AsyncMock()

        service = FormSupplierService(
            client1c_service=client1c_mock,
            corportal_service=corportal_mock,
            dadata_service=dadata_mock,
            diadoc_service=diadoc_mock,
            idoc_service=idoc_mock,
        )

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=user_without_suppliers)
            mock_engine.find = AsyncMock()
            mock_engine.save = AsyncMock()

            # Вызываем метод
            await service._set_main_user_flag(user_login="test@test.com", body=form_body)

            # Проверяем что find НЕ был вызван (логика не выполнялась)
            mock_engine.find.assert_not_called()
            mock_engine.save.assert_not_called()

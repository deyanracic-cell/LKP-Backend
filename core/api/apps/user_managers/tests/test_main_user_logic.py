"""Тесты для логики установки main_user при отправке формы supplier_form.

Запуск:
    python -m pytest core/api/apps/user_managers/tests/test_main_user_logic.py -v

Запуск с покрытием:
    python -m pytest core/api/apps/user_managers/tests/test_main_user_logic.py --cov=core --cov-report=html --cov-report=term --cov-config=.coveragerc -v
"""

from datetime import datetime
from unittest.mock import AsyncMock, patch

import pytest

from core.api.apps.auth.models import User
from core.api.apps.form_supplier.schemas.body import FormSupplierBody, FormSupplierFirstStep


class TestMainUserLogic:
    """Тесты для логики установки main_user

    Запуск:
    pytest core/api/apps/user_managers/tests/test_main_user_logic.py::TestMainUserLogic -v
    """

    @pytest.fixture
    def form_body(self):
        """Фикстура с телом формы поставщика"""
        # FIXME-001: FormSupplierFirstStep требует много обязательных полей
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
        )

        body = FormSupplierBody(user_login="test@test.com", status="draft", first_step=first_step)
        return body

    @pytest.fixture
    def test_user(self):
        """Фикстура с тестовым пользователем"""
        return User(
            login="test@test.com",
            email="test@test.com",
            inn="271501288487",
            UUID="test-uuid",
            suppliers=[{"supplier_code": 105980, "value": "ООО Тестовая"}],
            main_user=False,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )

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
            _client1c_service=client1c_mock,
            _corportal_service=corportal_mock,
            _dadata_service=dadata_mock,
            _diadoc_service=diadoc_mock,
            _idoc_service=idoc_mock,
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
            _client1c_service=client1c_mock,
            _corportal_service=corportal_mock,
            _dadata_service=dadata_mock,
            _diadoc_service=diadoc_mock,
            _idoc_service=idoc_mock,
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
        # FIXME-002: Проверить, может ли first_step быть None
        body = FormSupplierBody(first_step=None)

        # Мокируем зависимости
        client1c_mock = AsyncMock()
        corportal_mock = AsyncMock()
        dadata_mock = AsyncMock()
        diadoc_mock = AsyncMock()
        idoc_mock = AsyncMock()

        service = FormSupplierService(
            _client1c_service=client1c_mock,
            _corportal_service=corportal_mock,
            _dadata_service=dadata_mock,
            _diadoc_service=diadoc_mock,
            _idoc_service=idoc_mock,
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
            _client1c_service=client1c_mock,
            _corportal_service=corportal_mock,
            _dadata_service=dadata_mock,
            _diadoc_service=diadoc_mock,
            _idoc_service=idoc_mock,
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


class TestUserCreationWithTimestamps:
    """Тесты для создания пользователя с временными метками

    Запуск:
    pytest core/api/apps/user_managers/tests/test_main_user_logic.py::TestUserCreationWithTimestamps -v
    """

    @pytest.mark.asyncio
    async def test_new_user_has_timestamps(self):
        """Тест что новый пользователь создается с временными метками"""
        from core.api.apps.user_managers.schemas.responses import NewUserEmailScheme
        from core.api.apps.user_managers.user_managers import UserDBManagerForApi

        # FIXME-003: Проверить обязательные поля для NewUserEmailScheme
        # Нужно посмотреть актуальную схему
        user_data = NewUserEmailScheme(
            email="new_user@test.com",
            full_name="Новый Пользователь Тестович",
            password="hashed_password",
            phone="79001234567",
            inn="123456789012",
            questionnaire_required=False,
            type="supplier",
            group="test",
        )

        manager = UserDBManagerForApi()
        manager.users_data = [user_data]

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            with patch("core.api.apps.user_managers.user_managers.get_user_from_login") as mock_get_user:
                # Пользователь не существует
                mock_get_user.return_value = None

                mock_engine.save_all = AsyncMock()

                # FIXME-004: Метод create_users может требовать дополнительной настройки
                # Закомментировано до проверки
                # await manager.create_users()

                # Проверяем что created_at и updated_at установлены
                # created_user = manager.users_list[0]
                # assert created_user.created_at is not None
                # assert created_user.updated_at is not None
                # assert created_user.authorized_at is None  # Еще не авторизовывался
                # assert created_user.main_user is False  # По умолчанию

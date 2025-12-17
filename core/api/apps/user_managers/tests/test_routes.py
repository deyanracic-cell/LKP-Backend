"""Тесты для роутов user_managers (check_users, update_access_permission).

Запуск:
    python -m pytest core/api/apps/user_managers/tests/test_routes.py -v

Запуск с покрытием:
    python -m pytest core/api/apps/user_managers/tests/test_routes.py --cov=core --cov-report=html --cov-report=term --cov-config=.coveragerc -v
"""

from datetime import datetime
from unittest.mock import AsyncMock, patch

import pytest
from fastapi import status
from odmantic import ObjectId

from core.api.apps.auth.models import Role, User
from core.base.test_base import BaseTestCase


class TestCheckUsersEndpoint(BaseTestCase):
    """Тесты для GET /user_handlers/check_users

    Запуск тестов этого класса:
    pytest core/api/apps/user_managers/tests/test_routes.py::TestCheckUsersEndpoint -v
    """

    @pytest.fixture
    def mock_users(self):
        """Фикстура с тестовыми пользователями"""
        role1_id = ObjectId()
        role2_id = ObjectId()

        user1 = User(
            login="user1@test.com",
            email="user1@test.com",
            phone="79001234567",
            name="Иванов Иван Иванович",
            inn="271501288487",
            UUID="f3e2c3c0-4fd1-11f0-813d-005056bfd25b",
            suppliers=[{"supplier_code": 105980, "value": "ООО Тестовая компания"}],
            current_supplier={"name": "ООО Тестовая компания"},
            roles=[role1_id, role2_id],
            main_user=True,
            created_at=datetime(2025, 1, 1, 10, 0, 0),
            updated_at=datetime(2025, 1, 15, 15, 30, 0),
            authorized_at=datetime(2025, 12, 17, 8, 0, 0),
        )

        user2 = User(
            login="user2@test.com",
            email="user2@test.com",
            phone="79009876543",
            name="Петров Петр Петрович",
            inn="271501288487",
            UUID="a1b2c3d4-5e6f-7g8h-9i0j-k1l2m3n4o5p6",
            suppliers=[{"supplier_code": 105980, "value": "ООО Тестовая компания"}],
            current_supplier={"name": "ООО Тестовая компания"},
            roles=[role1_id],
            main_user=False,
            created_at=datetime(2025, 1, 10, 12, 0, 0),
            updated_at=datetime(2025, 1, 10, 12, 0, 0),
            authorized_at=datetime(2025, 12, 16, 10, 30, 0),
        )

        return [user1, user2], [role1_id, role2_id]

    @pytest.fixture
    def mock_roles(self, mock_users):
        """Фикстура с тестовыми ролями"""
        _, role_ids = mock_users
        role1 = Role(id=role_ids[0], name="supplier_form", access=[], disabled=False)
        role2 = Role(id=role_ids[1], name="invoice", access=[], disabled=False)
        return [role1, role2]

    @pytest.mark.asyncio
    async def test_check_users_success(self, async_client, mock_users, mock_roles):
        """Тест успешного получения списка пользователей по supplierId"""
        users, _ = mock_users

        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            with patch("core.srv.security.dependencies.RequestVerificationService.verify_token_header"):
                # Мокируем поиск пользователей
                mock_engine.find = AsyncMock(return_value=users)

                # Мокируем поиск ролей для каждого пользователя
                async def mock_find_one(model, condition):
                    if model == Role:
                        for role in mock_roles:
                            if role.id == condition:
                                return role
                    return None

                mock_engine.find_one = AsyncMock(side_effect=mock_find_one)

                response = await async_client.get("/api/v1.0/user_handlers/check_users?supplierId=105980")

                assert response.status_code == status.HTTP_200_OK
                data = response.json()

                assert data["resultCode"] == 0
                assert len(data["data"]) == 2

                # Проверка первого пользователя
                user1_data = data["data"][0]
                assert user1_data["email"] == "user1@test.com"
                assert user1_data["main_user"] is True
                assert user1_data["authorized_at"] == "17.12.2025"
                assert "supplier_form" in user1_data["roles"]
                assert "invoice" in user1_data["roles"]

                # Проверка второго пользователя
                user2_data = data["data"][1]
                assert user2_data["email"] == "user2@test.com"
                assert user2_data["main_user"] is False
                assert user2_data["authorized_at"] == "16.12.2025"
                assert "supplier_form" in user2_data["roles"]

    @pytest.mark.asyncio
    async def test_check_users_no_users_found(self, async_client):
        """Тест когда пользователи не найдены"""
        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=[])

            response = await async_client.get("/api/v1.0/user_handlers/check_users?supplierId=999999")

            assert response.status_code == status.HTTP_200_OK
            data = response.json()

            assert data["resultCode"] == 0
            assert len(data["data"]) == 0

    @pytest.mark.asyncio
    async def test_check_users_missing_supplier_id(self, async_client):
        """Тест когда supplierId не передан"""
        response = await async_client.get("/api/v1.0/user_handlers/check_users")

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestUpdateAccessPermissionEndpoint(BaseTestCase):
    """Тесты для POST /user_handlers/update_access_permission

    Запуск:
    pytest core/api/apps/user_managers/tests/test_routes.py::TestUpdateAccessPermissionEndpoint -v
    """

    @pytest.fixture
    def mock_users_for_update(self):
        """Фикстура с пользователями для обновления"""
        role_id = ObjectId()

        user1 = User(
            login="user1@test.com",
            email="user1@test.com",
            phone="79001234567",
            name="Иванов Иван Иванович",
            inn="271501288487",
            UUID="f3e2c3c0-4fd1-11f0-813d-005056bfd25b",
            suppliers=[{"supplier_code": 105980, "value": "ООО Тестовая компания"}],
            current_supplier={"name": "ООО Тестовая компания"},
            roles=[role_id],
            main_user=True,
            created_at=datetime(2025, 1, 1, 10, 0, 0),
            updated_at=datetime(2025, 1, 15, 15, 30, 0),
            authorized_at=datetime(2025, 12, 17, 8, 0, 0),
        )

        user2 = User(
            login="user2@test.com",
            email="user2@test.com",
            phone="79009876543",
            name="Петров Петр Петрович",
            inn="271501288487",
            UUID="a1b2c3d4-5e6f-7g8h-9i0j-k1l2m3n4o5p6",
            suppliers=[{"supplier_code": 105980, "value": "ООО Тестовая компания"}],
            current_supplier={"name": "ООО Тестовая компания"},
            roles=[role_id],
            main_user=False,
            created_at=datetime(2025, 1, 10, 12, 0, 0),
            updated_at=datetime(2025, 1, 10, 12, 0, 0),
            authorized_at=datetime(2025, 12, 16, 10, 30, 0),
        )

        return [user1, user2], role_id

    @pytest.mark.asyncio
    async def test_update_access_permission_success(self, async_client, mock_users_for_update):
        """Тест успешного переключения главного пользователя"""
        users, role_id = mock_users_for_update
        role = Role(id=role_id, name="supplier_form", description="Анкета поставщика")

        request_data = [
            {"email": "user1@test.com", "main_user": False},
            {"email": "user2@test.com", "main_user": True},
        ]

        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:

            async def mock_find_one(model, condition):
                if model == User:
                    for user in users:
                        if user.email == condition:
                            return user
                elif model == Role:
                    if role.id == condition:
                        return role
                return None

            mock_engine.find_one = AsyncMock(side_effect=mock_find_one)
            mock_engine.save = AsyncMock()

            response = await async_client.post("/api/v1.0/user_handlers/update_access_permission", json=request_data)

            assert response.status_code == status.HTTP_200_OK
            data = response.json()

            assert data["resultCode"] == 0
            assert len(data["data"]) == 2

            # Проверяем что флаги обновились
            user1_updated = data["data"][0]
            user2_updated = data["data"][1]

            # Находим пользователей по email
            if user1_updated["email"] == "user1@test.com":
                assert user1_updated["main_user"] is False
                assert user2_updated["main_user"] is True
            else:
                assert user2_updated["main_user"] is False
                assert user1_updated["main_user"] is True

    @pytest.mark.asyncio
    async def test_update_access_permission_multiple_main_users(self, async_client):
        """Тест что нельзя установить несколько главных пользователей"""
        request_data = [
            {"email": "user1@test.com", "main_user": True},
            {"email": "user2@test.com", "main_user": True},
        ]

        response = await async_client.post("/api/v1.0/user_handlers/update_access_permission", json=request_data)

        # Ожидаем ошибку валидации
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        data = response.json()
        assert "messages" in data

    @pytest.mark.asyncio
    async def test_update_access_permission_no_main_user(self, async_client):
        """Тест что должен быть хотя бы один главный пользователь"""
        request_data = [
            {"email": "user1@test.com", "main_user": False},
            {"email": "user2@test.com", "main_user": False},
        ]

        response = await async_client.post("/api/v1.0/user_handlers/update_access_permission", json=request_data)

        # Ожидаем ошибку валидации
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        data = response.json()
        assert "messages" in data


class TestUserTimestamps(BaseTestCase):
    """Тесты для временных меток пользователя

    Запуск:
    pytest core/api/apps/user_managers/tests/test_routes.py::TestUserTimestamps -v
    """

    @pytest.mark.asyncio
    async def test_authorized_at_updated_on_login(self):
        """Тест что authorized_at обновляется при логине"""
        from datetime import datetime

        from core.api.apps.auth.service_v1 import AuthService

        # Создаем тестового пользователя
        test_user = User(
            login="test@test.com",
            email="test@test.com",
            UUID="test-uuid",
            suppliers=[],
            authorized_at=None,  # Еще не авторизовывался
        )

        # Мокируем зависимости
        user_repository_mock = AsyncMock()
        user_repository_mock.save_user = AsyncMock()

        user_security_service_mock = AsyncMock()
        mock_token_data = type(
            "TokenData", (), {"access_token": "token", "refresh_token": "refresh", "expires_in": 3600}
        )()
        user_security_service_mock.create_token_data_by_user.return_value = mock_token_data

        client1c_mock = AsyncMock()
        client1c_mock.get_user_suppliers.return_value = {
            "data": {"suppliers": [], "currentSupplier": None},
            "error": 0,
        }

        sms_service_mock = AsyncMock()
        corportal_service_mock = AsyncMock()

        service = AuthService(
            _user_repository=user_repository_mock,
            _user_security_service=user_security_service_mock,
            _client1c_service=client1c_mock,
            _sms_service=sms_service_mock,
            _corportal_service=corportal_service_mock,
        )

        # Мокируем user_get_services
        service.user_get_services = AsyncMock(return_value=[])

        # Вызываем _login
        await service._login(test_user)

        # Проверяем что authorized_at был установлен
        assert test_user.authorized_at is not None
        assert isinstance(test_user.authorized_at, datetime)

        # Проверяем что updated_at тоже был установлен
        assert test_user.updated_at is not None

        # Проверяем что save_user был вызван
        user_repository_mock.save_user.assert_called_once_with(user=test_user)

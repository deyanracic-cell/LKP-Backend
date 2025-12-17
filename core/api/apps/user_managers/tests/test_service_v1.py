"""Тесты для сервиса user_managers.

Запуск:
    python -m pytest core/api/apps/user_managers/tests/test_service_v1.py -v

Запуск с покрытием:
    python -m pytest core/api/apps/user_managers/tests/test_service_v1.py --cov=core --cov-report=html --cov-report=term --cov-config=.coveragerc -v
"""

from datetime import datetime
from unittest.mock import AsyncMock, patch

import pytest
from odmantic import ObjectId

from core.api.apps.auth.models import Role, User
from core.api.apps.user_managers.schemas.responses import UserCheckDataScheme
from core.api.apps.user_managers.service_v1 import UserManagersService


class TestUserManagersService:
    """Тесты для UserManagersService

    Запуск:
    pytest core/api/apps/user_managers/tests/test_service_v1.py::TestUserManagersService -v
    """

    @pytest.fixture
    def service(self):
        """Фикстура для создания сервиса"""
        client1c_mock = AsyncMock()
        return UserManagersService(client1c_service=client1c_mock)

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
            authorized_at=None,  # Никогда не авторизовывался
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
    async def test_check_users_handler_success(self, service, mock_users, mock_roles):
        """Тест успешного получения пользователей по supplierId"""
        users, _ = mock_users

        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=users)

            async def mock_find_one(model, condition):
                if model == Role:
                    for role in mock_roles:
                        if role.id == condition:
                            return role
                return None

            mock_engine.find_one = AsyncMock(side_effect=mock_find_one)

            result = await service.check_users_handler(supplier_id=105980)

            assert len(result) == 2
            assert isinstance(result[0], UserCheckDataScheme)

            # Проверка первого пользователя
            assert result[0].email == "user1@test.com"
            assert result[0].main_user is True
            assert result[0].authorized_at == "17.12.2025"
            assert len(result[0].roles) == 2
            assert "supplier_form" in result[0].roles
            assert "invoice" in result[0].roles

            # Проверка второго пользователя
            assert result[1].email == "user2@test.com"
            assert result[1].main_user is False
            assert result[1].authorized_at is None  # Никогда не авторизовывался
            assert len(result[1].roles) == 1

    @pytest.mark.asyncio
    async def test_check_users_handler_no_users(self, service):
        """Тест когда пользователи не найдены"""
        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=[])

            result = await service.check_users_handler(supplier_id=999999)

            assert len(result) == 0

    @pytest.mark.asyncio
    async def test_check_users_handler_name_parsing(self, service, mock_roles):
        """Тест корректного разбора ФИО пользователя"""
        role_id = ObjectId()

        user = User(
            login="test@test.com",
            email="test@test.com",
            name="Сидоров Сидор Сидорович",
            inn="123456789012",
            UUID="test-uuid",
            suppliers=[{"supplier_code": 100, "value": "Компания"}],
            roles=[role_id],
            main_user=False,
        )

        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=[user])

            async def mock_find_one(model, condition):
                if model == Role:
                    return Role(id=role_id, name="test_role", access=[], disabled=False)
                return None

            mock_engine.find_one = AsyncMock(side_effect=mock_find_one)

            result = await service.check_users_handler(supplier_id=100)

            assert len(result) == 1
            assert result[0].surname == "Сидоров"
            assert result[0].firstname == "Сидор"
            assert result[0].patronymic == "Сидорович"

    @pytest.mark.asyncio
    async def test_update_access_permission_handler_success(self, service, mock_users, mock_roles):
        """Тест успешного обновления флага main_user"""
        users, _ = mock_users

        users_data = [
            {"email": "user1@test.com", "main_user": False, "name": "ООО Тестовая компания"},
            {"email": "user2@test.com", "main_user": True, "name": "ООО Тестовая компания"},
        ]

        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:

            async def mock_find_one(model, condition):
                if model == User:
                    for user in users:
                        if user.email == condition:
                            return user
                elif model == Role:
                    for role in mock_roles:
                        if role.id == condition:
                            return role
                return None

            mock_engine.find_one = AsyncMock(side_effect=mock_find_one)
            mock_engine.save = AsyncMock()

            result = await service.update_access_permission_handler(users_data)

            assert len(result) == 2
            assert mock_engine.save.call_count == 2

            # Проверяем что пользователи обновились
            assert users[0].main_user is False
            assert users[1].main_user is True

    @pytest.mark.asyncio
    async def test_update_access_permission_handler_multiple_main_users(self, service):
        """Тест что нельзя установить несколько main_user=True"""
        users_data = [
            {"email": "user1@test.com", "main_user": True},
            {"email": "user2@test.com", "main_user": True},
        ]

        with pytest.raises(ValueError) as exc_info:
            await service.update_access_permission_handler(users_data)

        assert "Ровно один пользователь должен иметь main_user=true" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_update_access_permission_handler_no_main_user(self, service):
        """Тест что должен быть хотя бы один main_user=True"""
        users_data = [
            {"email": "user1@test.com", "main_user": False},
            {"email": "user2@test.com", "main_user": False},
        ]

        with pytest.raises(ValueError) as exc_info:
            await service.update_access_permission_handler(users_data)

        assert "Ровно один пользователь должен иметь main_user=true" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_update_access_permission_handler_user_not_found(self, service):
        """Тест когда пользователь не найден"""
        users_data = [{"email": "nonexistent@test.com", "main_user": True}]

        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=None)

            result = await service.update_access_permission_handler(users_data)

            # Пользователь не найден, поэтому результат пустой
            assert len(result) == 0

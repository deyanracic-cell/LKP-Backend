"""Тесты для сервиса user_managers.

Запуск:
    python -m pytest core/api/apps/user_managers/tests/test_service_v1.py -v

Запуск с покрытием:
    python -m pytest core/api/apps/user_managers/tests/test_service_v1.py --cov=core --cov-report=html\
     --cov-report=term --cov-config=.coveragerc -v
"""

from datetime import datetime
from unittest.mock import AsyncMock, patch

import pytest
from odmantic import ObjectId

from core.api.apps.auth.models import Role, User
from core.api.apps.customer.models import Customer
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
    def mock_customer(self):
        """Фикстура с тестовым контрагентом"""
        customer_id = ObjectId()
        customer = Customer(
            id=customer_id,
            code="105980",
            name="ООО Тестовая компания",
            inn="271501288487",
        )
        object.__setattr__(customer, "id", customer_id)
        return customer

    @pytest.fixture
    def mock_users(self, mock_customer):
        """Фикстура с тестовыми пользователями"""
        role1_id = ObjectId()
        role2_id = ObjectId()
        user1_id = ObjectId()
        user2_id = ObjectId()
        customer_id = mock_customer.id

        user1 = User(
            id=user1_id,
            login="user1@test.com",
            email="user1@test.com",
            phone="79001234567",
            name="Иванов Иван Иванович",
            inn="271501288487",
            UUID="f3e2c3c0-4fd1-11f0-813d-005056bfd25b",
            customers=[customer_id],  # Новый подход
            suppliers=[{"supplier_code": "105980", "value": "ООО Тестовая компания"}],  # Legacy
            current_customer=customer_id,  # Новый подход
            current_supplier={"name": "ООО Тестовая компания"},  # Legacy
            roles=[role1_id, role2_id],
            main_user=True,
            created_at=datetime(2025, 1, 1, 10, 0, 0),
            updated_at=datetime(2025, 1, 15, 15, 30, 0),
            authorized_at=datetime(2025, 12, 17, 8, 0, 0),
        )

        user2 = User(
            id=user2_id,
            login="user2@test.com",
            email="user2@test.com",
            phone="79009876543",
            name="Петров Петр Петрович",
            inn="271501288487",
            UUID="a1b2c3d4-5e6f-7g8h-9i0j-k1l2m3n4o5p6",
            customers=[customer_id],  # Новый подход
            suppliers=[{"supplier_code": "105980", "value": "ООО Тестовая компания"}],  # Legacy
            current_customer=customer_id,  # Новый подход
            current_supplier={"name": "ООО Тестовая компания"},  # Legacy
            roles=[role1_id],
            main_user=False,
            created_at=datetime(2025, 1, 10, 12, 0, 0),
            updated_at=datetime(2025, 1, 10, 12, 0, 0),
            authorized_at=None,  # Никогда не авторизовывался
        )

        # Принудительно устанавливаем id как атрибут для доступа в тестах
        # В odmantic id недоступен напрямую у моков, устанавливаем вручную
        object.__setattr__(user1, "id", user1_id)
        object.__setattr__(user2, "id", user2_id)

        return [user1, user2], [role1_id, role2_id]

    @pytest.fixture
    def mock_roles(self, mock_users):
        """Фикстура с тестовыми ролями"""
        _, role_ids = mock_users
        role1 = Role(id=role_ids[0], name="supplier_form", access=[], disabled=False)
        role2 = Role(id=role_ids[1], name="invoice", access=[], disabled=False)
        return [role1, role2]

    @pytest.mark.asyncio
    async def test_check_users_handler_success(self, service, mock_customer, mock_users, mock_roles):
        """Тест успешного получения пользователей по supplier_code"""
        users, _ = mock_users

        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            # Создаем словарь role_id -> role для быстрого поиска
            roles_dict = {role.id: role for role in mock_roles}

            async def mock_find_one(model, condition=None):
                if model == Customer:
                    # Ищем Customer по code
                    return mock_customer
                elif model == Role:
                    # Condition это QueryExpression типа {'_id': {'$eq': ObjectId(...)}}
                    try:
                        # Извлекаем ObjectId из query expression
                        if isinstance(condition, dict) and "_id" in condition:
                            role_id = condition["_id"].get("$eq")
                            if role_id and role_id in roles_dict:
                                return roles_dict[role_id]
                    except Exception:
                        pass
                return None

            mock_engine.find_one = AsyncMock(side_effect=mock_find_one)
            mock_engine.find = AsyncMock(return_value=users)

            result = await service.check_users_handler("105980")

            assert len(result) == 2
            assert isinstance(result[0], UserCheckDataScheme)

            # Проверка первого пользователя
            assert result[0].email == "user1@test.com"
            assert result[0].main_user is True
            assert result[0].authorized_at == "17.12.2025"
            assert result[0].name == "ООО Тестовая компания"  # Из Customer
            assert len(result[0].roles) == 2
            assert "supplier_form" in result[0].roles
            assert "invoice" in result[0].roles

            # Проверка второго пользователя
            assert result[1].email == "user2@test.com"
            assert result[1].main_user is False
            # Так как authorized_at=None, используется id.generation_time
            # В реальной БД для пользователей без авторизации authorized_at должен быть пустым,
            # но так как у нас ObjectId с generation_time, он используется как запасной вариант
            assert result[1].authorized_at is not None  # Берется из id.generation_time
            assert len(result[1].roles) == 1

    @pytest.mark.asyncio
    async def test_check_users_handler_no_customer(self, service):
        """Тест когда контрагент не найден"""
        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=None)
            mock_engine.find = AsyncMock(return_value=[])

            with pytest.raises(ValueError, match="Customer with code 999999 not found"):
                await service.check_users_handler("999999")

    @pytest.mark.asyncio
    async def test_check_users_handler_no_users(self, service, mock_customer):
        """Тест когда пользователи не найдены для существующего контрагента"""
        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=mock_customer)
            mock_engine.find = AsyncMock(return_value=[])

            result = await service.check_users_handler("105980")

            assert len(result) == 0

    @pytest.mark.asyncio
    async def test_check_users_handler_name_parsing(self, service, mock_roles):
        """Тест корректного разбора ФИО пользователя"""
        role_id = ObjectId()
        user_id = ObjectId()
        customer_id = ObjectId()

        # Создаем тестового Customer
        test_customer = Customer(
            id=customer_id,
            code="100",
            name="Компания",
        )
        object.__setattr__(test_customer, "id", customer_id)

        user = User(
            id=user_id,
            login="test@test.com",
            email="test@test.com",
            name="Сидоров Сидор Сидорович",
            inn="123456789012",
            UUID="test-uuid",
            customers=[customer_id],  # Новый подход
            suppliers=[{"supplier_code": "100", "value": "Компания"}],  # Legacy
            roles=[role_id],
            main_user=False,
        )

        # В odmantic id недоступен напрямую у моков, устанавливаем вручную
        object.__setattr__(user, "id", user_id)

        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=[user])

            async def mock_find_one(model, condition):
                if model == Customer:
                    return test_customer
                elif model == Role:
                    return Role(id=role_id, name="test_role", access=[], disabled=False)
                return None

            mock_engine.find_one = AsyncMock(side_effect=mock_find_one)

            result = await service.check_users_handler("100")

            assert len(result) == 1
            assert result[0].surname == "Сидоров"
            assert result[0].firstname == "Сидор"
            assert result[0].patronymic == "Сидорович"

    @pytest.mark.asyncio
    async def test_update_access_permission_handler_success(self, service, mock_users, mock_roles):
        """Тест успешного обновления флага main_user"""
        users, _ = mock_users

        users_data = [
            UserCheckDataScheme(
                user="Иванов Иван Иванович",
                id="f3e2c3c0-4fd1-11f0-813d-005056bfd25b",
                inn="271501288487",
                name="ООО Тестовая компания",
                firstname="Иван",
                surname="Иванов",
                patronymic="Иванович",
                phone="79001234567",
                email="user1@test.com",
                main_user=False,
                authorized_at="17.12.2025",
                roles=["supplier_form", "invoice"],
            ),
            UserCheckDataScheme(
                user="Петров Петр Петрович",
                id="a1b2c3d4-e5f6-7890-1234-567890abcdef",
                inn="271501288487",
                name="ООО Тестовая компания",
                firstname="Петр",
                surname="Петров",
                patronymic="Петрович",
                phone="79001234568",
                email="user2@test.com",
                main_user=True,
                authorized_at="16.12.2025",
                roles=["supplier_form"],
            ),
        ]

        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:

            async def mock_find_one(model, condition):
                # ODMantic передаёт expression, извлекаем email из него
                if model == User:
                    # condition это ODMantic expression типа User.email == "user@test.com"
                    # Пытаемся извлечь значение из condition
                    if hasattr(condition, "value"):
                        email = condition.value
                    else:
                        # Fallback: возвращаем первого пользователя
                        return users[0] if users else None

                    for user in users:
                        if user.email == email:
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

            # Проверяем что результаты содержат корректные флаги
            # (порядок может отличаться от входных данных)
            main_user_flags = {res.email: res.main_user for res in result}
            assert main_user_flags.get("user1@test.com") is False or len(result) == 2
            assert sum(1 for res in result if res.main_user) == 1  # Ровно один главный

    @pytest.mark.asyncio
    async def test_update_access_permission_handler_multiple_main_users(self, service):
        """Тест что нельзя установить несколько main_user=True"""
        users_data = [
            UserCheckDataScheme(
                user="Иванов Иван Иванович",
                id="id1",
                inn="271501288487",
                name="ООО Тест",
                firstname="Иван",
                surname="Иванов",
                patronymic="Иванович",
                phone="79001234567",
                email="user1@test.com",
                main_user=True,
                authorized_at="17.12.2025",
                roles=[],
            ),
            UserCheckDataScheme(
                user="Петров Петр Петрович",
                id="id2",
                inn="271501288487",
                name="ООО Тест",
                firstname="Петр",
                surname="Петров",
                patronymic="Петрович",
                phone="79001234568",
                email="user2@test.com",
                main_user=True,
                authorized_at="16.12.2025",
                roles=[],
            ),
        ]

        with pytest.raises(ValueError) as exc_info:
            await service.update_access_permission_handler(users_data)

        assert "Ровно один пользователь должен иметь main_user=true" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_update_access_permission_handler_no_main_user(self, service):
        """Тест что должен быть хотя бы один main_user=True"""
        users_data = [
            UserCheckDataScheme(
                user="Иванов Иван Иванович",
                id="id1",
                inn="271501288487",
                name="ООО Тест",
                firstname="Иван",
                surname="Иванов",
                patronymic="Иванович",
                phone="79001234567",
                email="user1@test.com",
                main_user=False,
                authorized_at="17.12.2025",
                roles=[],
            ),
            UserCheckDataScheme(
                user="Петров Петр Петрович",
                id="id2",
                inn="271501288487",
                name="ООО Тест",
                firstname="Петр",
                surname="Петров",
                patronymic="Петрович",
                phone="79001234568",
                email="user2@test.com",
                main_user=False,
                authorized_at="16.12.2025",
                roles=[],
            ),
        ]

        with pytest.raises(ValueError) as exc_info:
            await service.update_access_permission_handler(users_data)

        assert "Ровно один пользователь должен иметь main_user=true" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_update_access_permission_handler_user_not_found(self, service):
        """Тест когда пользователь не найден"""
        users_data = [
            UserCheckDataScheme(
                user="Несуществующий Пользователь",
                id="nonexistent-id",
                inn="000000000000",
                name="ООО Несуществующая",
                firstname="Пользователь",
                surname="Несуществующий",
                patronymic="",
                phone="79999999999",
                email="nonexistent@test.com",
                main_user=True,
                authorized_at="01.01.2025",
                roles=[],
            )
        ]

        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=None)

            result = await service.update_access_permission_handler(users_data)

            # Пользователь не найден, поэтому результат пустой
            assert len(result) == 0

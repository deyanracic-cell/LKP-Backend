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
from core.api.apps.user_managers.schemas.responses import (
    AccessGroupOperationScheme,
    UserAccessGroupsOperationsScheme,
    UserCheckDataScheme,
)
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
                    # Условие это выражение запроса типа {'_id': {'$eq': ObjectId(...)}}
                    try:
                        # Извлекаем ObjectId из выражения запроса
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
            assert result[0].main_user is False
            assert result[0].authorized_at == "17.12.2025"
            assert result[0].name == "ООО Тестовая компания"  # Из Customer
            assert len(result[0].roles) == 2
            assert "supplier_form" in result[0].roles
            assert "invoice" in result[0].roles
            assert result[0].services == []
            assert result[0].currentUser is False

            # Проверка второго пользователя
            assert result[1].email == "user2@test.com"
            assert result[1].main_user is False
            assert result[1].authorized_at is not None  # Берется из времени создания ObjectId
            assert len(result[1].roles) == 1
            assert result[1].services == []
            assert result[1].currentUser is False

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
            assert result[0].services == []
            assert result[0].currentUser is False

    @pytest.mark.asyncio
    async def test_check_users_handler_with_services_and_current_user(self, service, mock_customer):
        """Тест проверки полей services и currentUser"""
        role_id = ObjectId()
        user1_id = ObjectId()
        user2_id = ObjectId()
        customer_id = mock_customer.id

        # Пользователь 1 с сервисами (текущий)
        current_user = User(
            id=user1_id,
            login="current@test.com",
            email="current@test.com",
            phone="79001111111",
            name="Текущий Пользователь Тест",
            inn="111111111111",
            UUID="current-uuid-123",
            customers=[customer_id],
            roles=[role_id],
            services=["service1", "service2", "service3"],
            main_user=True,
            authorized_at=datetime(2025, 12, 20, 10, 0, 0),
        )
        object.__setattr__(current_user, "id", user1_id)

        # Пользователь 2 без сервисов (другой)
        other_user = User(
            id=user2_id,
            login="other@test.com",
            email="other@test.com",
            phone="79002222222",
            name="Другой Пользователь",
            inn="222222222222",
            UUID="other-uuid-456",
            customers=[customer_id],
            roles=[role_id],
            services=[],
            main_user=False,
            authorized_at=datetime(2025, 12, 19, 10, 0, 0),
        )
        object.__setattr__(other_user, "id", user2_id)

        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(
                side_effect=lambda model, condition: (
                    mock_customer
                    if model == Customer
                    else Role(id=role_id, name="test_role", access=[], disabled=False)
                )
            )
            mock_engine.find = AsyncMock(return_value=[current_user, other_user])

            # Вызов с указанием текущего пользователя
            result = await service.check_users_handler("105980", current_user=current_user)

            assert len(result) == 2

            # Проверяем первого пользователя (текущий)
            current_result = next((r for r in result if r.email == "current@test.com"), None)
            assert current_result is not None
            assert current_result.services == ["service1", "service2", "service3"]
            assert current_result.currentUser is True

            # Проверяем второго пользователя (другой)
            other_result = next((r for r in result if r.email == "other@test.com"), None)
            assert other_result is not None
            assert other_result.services == []
            assert other_result.currentUser is False

    @pytest.mark.asyncio
    async def test_check_users_handler_without_current_user(self, service, mock_customer):
        """Тест проверки когда current_user не передан"""
        role_id = ObjectId()
        user_id = ObjectId()
        customer_id = mock_customer.id

        user = User(
            id=user_id,
            login="test@test.com",
            email="test@test.com",
            phone="79003333333",
            name="Тестовый Пользователь",
            inn="333333333333",
            UUID="test-uuid-789",
            customers=[customer_id],
            roles=[role_id],
            services=["service_a", "service_b"],
            main_user=True,
            authorized_at=datetime(2025, 12, 18, 10, 0, 0),
        )
        object.__setattr__(user, "id", user_id)

        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(
                side_effect=lambda model, condition: (
                    mock_customer
                    if model == Customer
                    else Role(id=role_id, name="test_role", access=[], disabled=False)
                )
            )
            mock_engine.find = AsyncMock(return_value=[user])

            # Вызов БЕЗ указания текущего пользователя
            result = await service.check_users_handler("105980", current_user=None)

            assert len(result) == 1
            assert result[0].services == ["service_a", "service_b"]
            assert result[0].currentUser is False  # Должен быть False, т.к. current_user=None


class TestUpdateAccessGroupsHandler:
    """Тесты для update_user_access_groups_handler

    Запуск:
    pytest core/api/apps/user_managers/tests/test_service_v1.py::TestUpdateAccessGroupsHandler -v
    """

    @pytest.fixture
    def service(self):
        """Фикстура для создания сервиса"""
        client1c_mock = AsyncMock()
        return UserManagersService(client1c_service=client1c_mock)

    @pytest.mark.asyncio
    async def test_update_access_groups_single_user(self, service):
        """Тест обновления access groups для одного пользователя"""
        users_data = [
            UserAccessGroupsOperationsScheme(
                id="user-id-1",
                email="test@test.com",
                operations=[
                    AccessGroupOperationScheme(id="op1", type="add", access_group="outsourcing"),
                    AccessGroupOperationScheme(id="op2", type="delete", access_group="invoice"),
                ],
            )
        ]

        mock_user = User(
            id=ObjectId(),
            login="test@test.com",
            email="test@test.com",
            roles=[],
        )

        with (
            patch(
                "core.api.apps.user_managers.service_v1.RolesUserManager.find_user_by_email",
                new=AsyncMock(return_value=mock_user),
            ),
            patch(
                "core.api.apps.user_managers.service_v1.RolesUserManager.check_missing_user",
                return_value=None,
            ),
            patch("core.api.apps.user_managers.service_v1.User1CApiManager") as mock_api_manager_class,
        ):
            mock_api_instance = AsyncMock()
            mock_api_manager_class.return_value = mock_api_instance

            await service.update_user_access_groups_handler(users_data)

            # Проверяем что User1CApiManager был создан
            mock_api_manager_class.assert_called_once()
            # Проверяем что метод send_access_groups_to_1c_sync был вызван
            mock_api_instance.send_access_groups_to_1c_sync.assert_called_once()

    @pytest.mark.asyncio
    async def test_update_access_groups_multiple_users(self, service):
        """Тест обновления access groups для нескольких пользователей"""
        users_data = [
            UserAccessGroupsOperationsScheme(
                id="user-id-1",
                email="user1@test.com",
                operations=[
                    AccessGroupOperationScheme(id="op1", type="add", access_group="outsourcing"),
                ],
            ),
            UserAccessGroupsOperationsScheme(
                id="user-id-2",
                email="user2@test.com",
                operations=[
                    AccessGroupOperationScheme(id="op2", type="delete", access_group="invoice"),
                    AccessGroupOperationScheme(id="op3", type="add", access_group="merchandising"),
                ],
            ),
            UserAccessGroupsOperationsScheme(
                email="user3@test.com",  # Без id
                operations=[
                    AccessGroupOperationScheme(type="add", access_group="schedule_delivery"),
                ],
            ),
        ]

        mock_users = [
            User(id=ObjectId(), login=f"user{i}@test.com", email=f"user{i}@test.com", roles=[]) for i in range(1, 4)
        ]

        async def mock_find_user(email):
            for user in mock_users:
                if user.email == email:
                    return user
            return None

        with (
            patch(
                "core.api.apps.user_managers.service_v1.RolesUserManager.find_user_by_email",
                new=AsyncMock(side_effect=mock_find_user),
            ),
            patch(
                "core.api.apps.user_managers.service_v1.RolesUserManager.check_missing_user",
                return_value=None,
            ),
            patch("core.api.apps.user_managers.service_v1.User1CApiManager") as mock_api_manager_class,
        ):
            mock_api_instance = AsyncMock()
            mock_api_manager_class.return_value = mock_api_instance

            await service.update_user_access_groups_handler(users_data)

            # Проверяем что User1CApiManager был создан один раз (используется один инстанс)
            mock_api_manager_class.assert_called_once()
            # Проверяем что метод send был вызван 3 раза (по одному на пользователя)
            assert mock_api_instance.send_access_groups_to_1c_sync.call_count == 3

    @pytest.mark.asyncio
    async def test_update_access_groups_empty_list(self, service):
        """Тест с пустым списком пользователей"""
        users_data = []

        with patch("core.api.apps.user_managers.service_v1.RolesUserManager") as mock_manager_class:
            await service.update_user_access_groups_handler(users_data)

            # Метод не должен быть вызван для пустого списка
            mock_manager_class.assert_not_called()

    @pytest.mark.asyncio
    async def test_update_access_groups_none_input(self, service):
        """Тест с None вместо списка"""
        with patch("core.api.apps.user_managers.service_v1.RolesUserManager") as mock_manager_class:
            await service.update_user_access_groups_handler(None)

            # Метод не должен быть вызван для None
            mock_manager_class.assert_not_called()

    @pytest.mark.asyncio
    async def test_update_access_groups_new_format_with_camelcase(self, service):
        """Тест нового формата с camelCase полями"""
        # Pydantic автоматически конвертирует accessGroup -> access_group благодаря алиасу
        users_data = [
            UserAccessGroupsOperationsScheme(
                id="5f85f36d6dfecacc68428a46",
                email="user@test.com",
                operations=[
                    AccessGroupOperationScheme(
                        id="op-uuid-1",
                        type="add",
                        access_group="outsourcing",  # алиас работает в обе стороны
                    ),
                ],
            )
        ]

        mock_user = User(
            id=ObjectId(),
            login="user@test.com",
            email="user@test.com",
            roles=[],
        )

        with (
            patch(
                "core.api.apps.user_managers.service_v1.RolesUserManager.find_user_by_email",
                new=AsyncMock(return_value=mock_user),
            ),
            patch(
                "core.api.apps.user_managers.service_v1.RolesUserManager.check_missing_user",
                return_value=None,
            ),
            patch("core.api.apps.user_managers.service_v1.User1CApiManager") as mock_api_manager_class,
        ):
            mock_api_instance = AsyncMock()
            mock_api_manager_class.return_value = mock_api_instance

            await service.update_user_access_groups_handler(users_data)

            # Проверяем что данные корректно переданы
            mock_api_instance.send_access_groups_to_1c_sync.assert_called_once()
            call_args = mock_api_instance.send_access_groups_to_1c_sync.call_args
            assert call_args[0][0].email == "user@test.com"
            assert call_args[0][1][0].access_group == "outsourcing"

    @pytest.mark.asyncio
    async def test_update_access_groups_batch_operations(self, service):
        """Тест batch операций с разными типами"""
        users_data = [
            UserAccessGroupsOperationsScheme(
                id="user-admin",
                email="admin@company.com",
                operations=[
                    AccessGroupOperationScheme(id="op1", type="add", access_group="outsourcing"),
                    AccessGroupOperationScheme(id="op2", type="add", access_group="merchandising"),
                    AccessGroupOperationScheme(id="op3", type="add", access_group="schedule_delivery"),
                    AccessGroupOperationScheme(id="op4", type="delete", access_group="invoice"),
                ],
            ),
        ]

        mock_user = User(
            id=ObjectId(),
            login="admin@company.com",
            email="admin@company.com",
            roles=[],
        )

        with (
            patch(
                "core.api.apps.user_managers.service_v1.RolesUserManager.find_user_by_email",
                new=AsyncMock(return_value=mock_user),
            ),
            patch(
                "core.api.apps.user_managers.service_v1.RolesUserManager.check_missing_user",
                return_value=None,
            ),
            patch("core.api.apps.user_managers.service_v1.User1CApiManager") as mock_api_manager_class,
        ):
            mock_api_instance = AsyncMock()
            mock_api_manager_class.return_value = mock_api_instance

            await service.update_user_access_groups_handler(users_data)

            # Проверяем что все 4 операции переданы
            mock_api_instance.send_access_groups_to_1c_sync.assert_called_once()
            call_args = mock_api_instance.send_access_groups_to_1c_sync.call_args
            assert len(call_args[0][1]) == 4

            # Проверяем типы операций
            operations = call_args[0][1]
            operation_types = [op.type for op in operations]
            assert operation_types.count("add") == 3
            assert operation_types.count("delete") == 1


class TestCreateUsersHandler:
    """Тесты для метода create_users_handler

    Запуск:
    pytest core/api/apps/user_managers/tests/test_service_v1.py::TestCreateUsersHandler -v
    """

    @pytest.fixture
    def service(self):
        """Фикстура для создания сервиса"""
        client1c_mock = AsyncMock()
        return UserManagersService(client1c_service=client1c_mock)

    @pytest.mark.asyncio
    async def test_create_users_handler_success(self, service):
        """Тест успешного создания пользователя"""
        from core.api.apps.user_managers.schemas.responses import NewUserScheme

        users_data = [
            NewUserScheme(
                email="newuser@test.com",
                password="hashed_password",
                full_name="New User",
                phone="+79001234567",
                supplier_codes=["100500"],
                inn="123456789012",
                type="ФЛ",
                group="Поставщик",
            )
        ]

        created_user = User(
            login="newuser@test.com",
            email="newuser@test.com",
            name="New User",
        )

        with patch("core.api.apps.user_managers.service_v1.UserDBManagerForApi") as mock_manager_class:
            mock_instance = AsyncMock()
            mock_instance.create_users = AsyncMock(return_value=[created_user])
            mock_manager_class.return_value = mock_instance

            result = await service.create_users_handler(users_data)

            assert result is not None
            assert len(result) == 1
            assert result[0].email == "newuser@test.com"
            mock_instance.create_users.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_users_handler_multiple_users(self, service):
        """Тест создания нескольких пользователей одновременно"""
        from core.api.apps.user_managers.schemas.responses import NewUserScheme

        users_data = [
            NewUserScheme(
                email=f"user{i}@test.com",
                password="hashed_password",
                full_name=f"User {i}",
                supplier_codes=["100500"],
            )
            for i in range(3)
        ]

        created_users = [User(login=f"user{i}@test.com", email=f"user{i}@test.com", name=f"User {i}") for i in range(3)]

        with patch("core.api.apps.user_managers.service_v1.UserDBManagerForApi") as mock_manager_class:
            mock_instance = AsyncMock()
            mock_instance.create_users = AsyncMock(return_value=created_users)
            mock_manager_class.return_value = mock_instance

            result = await service.create_users_handler(users_data)

            assert len(result) == 3
            for i, user in enumerate(result):
                assert user.email == f"user{i}@test.com"


class TestUpdateUserHandler:
    """Тесты для метода update_user_handler

    Запуск:
    pytest core/api/apps/user_managers/tests/test_service_v1.py::TestUpdateUserHandler -v
    """

    @pytest.fixture
    def service(self):
        """Фикстура для создания сервиса"""
        client1c_mock = AsyncMock()
        return UserManagersService(client1c_service=client1c_mock)

    @pytest.mark.asyncio
    async def test_update_user_handler_success(self, service):
        """Тест успешного обновления пользователя"""
        from core.api.apps.user_managers.schemas.responses import NewUserScheme

        user_data = NewUserScheme(
            email="existing@test.com",
            password="new_hashed_password",
            full_name="Updated Name",
            supplier_codes=["100500"],
        )

        with patch("core.api.apps.user_managers.service_v1.UserDBManagerForApi") as mock_manager_class:
            mock_instance = AsyncMock()
            mock_instance.update_user = AsyncMock()
            mock_manager_class.return_value = mock_instance

            await service.update_user_handler(user_data)

            mock_instance.update_user.assert_called_once()

    @pytest.mark.asyncio
    async def test_update_user_handler_with_services(self, service):
        """Тест обновления пользователя с сервисами"""
        from core.api.apps.user_managers.schemas.responses import NewUserScheme

        user_data = NewUserScheme(
            email="existing@test.com",
            password="new_hashed_password",
            full_name="Updated Name",
            supplier_codes=["100500"],
            services=["service1", "service2"],
        )

        with patch("core.api.apps.user_managers.service_v1.UserDBManagerForApi") as mock_manager_class:
            mock_instance = AsyncMock()
            mock_instance.update_user = AsyncMock()
            mock_manager_class.return_value = mock_instance

            await service.update_user_handler(user_data)

            mock_instance.update_user.assert_called_once()
            call_args = mock_manager_class.call_args
            assert call_args is not None


class TestUpdateUsersHandler:
    """Тесты для метода update_users_handler

    Запуск:
    pytest core/api/apps/user_managers/tests/test_service_v1.py::TestUpdateUsersHandler -v
    """

    @pytest.fixture
    def service(self):
        """Фикстура для создания сервиса"""
        client1c_mock = AsyncMock()
        return UserManagersService(client1c_service=client1c_mock)

    @pytest.mark.asyncio
    async def test_update_users_handler_success(self, service):
        """Тест успешного пакетного обновления пользователей"""
        from core.api.apps.user_managers.schemas.responses import NewUserScheme

        users_data = [
            NewUserScheme(
                email=f"user{i}@test.com",
                password="new_password",
                full_name=f"Updated User {i}",
                supplier_codes=["100500"],
            )
            for i in range(2)
        ]

        updated_users = [
            User(login=f"user{i}@test.com", email=f"user{i}@test.com", name=f"Updated User {i}") for i in range(2)
        ]

        with patch("core.api.apps.user_managers.service_v1.UserDBManagerForApi") as mock_manager_class:
            mock_instance = AsyncMock()
            mock_instance.update_users = AsyncMock(return_value=updated_users)
            mock_manager_class.return_value = mock_instance

            result = await service.update_users_handler(users_data)

            assert result is not None
            assert len(result) == 2
            mock_instance.update_users.assert_called_once()

    @pytest.mark.asyncio
    async def test_update_users_handler_single_user(self, service):
        """Тест пакетного обновления с одним пользователем"""
        from core.api.apps.user_managers.schemas.responses import NewUserScheme

        users_data = [
            NewUserScheme(
                email="single@test.com",
                password="new_password",
                full_name="Single User",
                supplier_codes=["100500"],
            )
        ]

        updated_user = User(login="single@test.com", email="single@test.com", name="Single User")

        with patch("core.api.apps.user_managers.service_v1.UserDBManagerForApi") as mock_manager_class:
            mock_instance = AsyncMock()
            mock_instance.update_users = AsyncMock(return_value=[updated_user])
            mock_manager_class.return_value = mock_instance

            result = await service.update_users_handler(users_data)

            assert len(result) == 1
            assert result[0].email == "single@test.com"


class TestCheckUsersHandlerEdgeCases:
    """Дополнительные тесты граничных случаев для check_users_handler

    Запуск:
    pytest core/api/apps/user_managers/tests/test_service_v1.py::TestCheckUsersHandlerEdgeCases -v
    """

    @pytest.fixture
    def service(self):
        """Фикстура для создания сервиса"""
        client1c_mock = AsyncMock()
        return UserManagersService(client1c_service=client1c_mock)

    @pytest.mark.asyncio
    async def test_check_users_handler_user_without_name(self, service):
        """Тест обработки пользователя без поля name"""
        customer_id = ObjectId()
        customer = Customer(id=customer_id, code="100", name="Test Company")
        object.__setattr__(customer, "id", customer_id)

        user_id = ObjectId()
        user = User(
            id=user_id,
            login="noname@test.com",
            email="noname@test.com",
            name=None,  # Нет имени
            customers=[customer_id],
            roles=[],
            services=[],
        )
        object.__setattr__(user, "id", user_id)

        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=customer)
            mock_engine.find = AsyncMock(return_value=[user])

            result = await service.check_users_handler("100")

            assert len(result) == 1
            assert result[0].user == ""
            assert result[0].surname == ""
            assert result[0].firstname == ""
            assert result[0].patronymic == ""

    @pytest.mark.asyncio
    async def test_check_users_handler_user_with_dict_services(self, service):
        """Тест обработки пользователя с сервисами в виде словаря (граничный случай)"""
        customer_id = ObjectId()
        customer = Customer(id=customer_id, code="100", name="Test Company")
        object.__setattr__(customer, "id", customer_id)

        user_id = ObjectId()
        user = User(
            id=user_id,
            login="user@test.com",
            email="user@test.com",
            name="Test User",
            customers=[customer_id],
            roles=[],
            services={"service1": "value1", "service2": "value2"},  # Словарь вместо списка
        )
        object.__setattr__(user, "id", user_id)

        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=customer)
            mock_engine.find = AsyncMock(return_value=[user])

            result = await service.check_users_handler("100")

            assert len(result) == 1
            # Должны извлечь ключи из словаря
            assert "service1" in result[0].services
            assert "service2" in result[0].services

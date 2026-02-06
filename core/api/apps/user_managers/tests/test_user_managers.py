"""Тесты для user_managers.py (UserDBManagerForApi и RolesUserManager).

Запуск:
    python -m pytest core/api/apps/user_managers/tests/test_user_managers.py -v

Запуск с покрытием:
    python -m pytest core/api/apps/user_managers/tests/test_user_managers.py --cov=core --cov-report=html\
     --cov-report=term --cov-config=.coveragerc -v
"""

from unittest.mock import AsyncMock, patch

import pytest
from odmantic import ObjectId

from core.api.apps.auth.models import User
from core.api.apps.customer.models import Customer
from core.api.apps.user_managers.schemas.responses import (
    AccessGroupOperationScheme,
    NewUserEmailScheme,
    UserAccessGroupsOperationsScheme,
)
from core.api.apps.user_managers.user_managers import RolesUserManager, User1CApiManager, UserDBManagerForApi


class TestUserDBManagerForApi:
    """Тесты для UserDBManagerForApi

    Запуск:
    pytest core/api/apps/user_managers/tests/test_user_managers.py::TestUserDBManagerForApi -v
    """

    @pytest.fixture
    def sample_user_data(self):
        """Фикстура с данными пользователя"""
        return NewUserEmailScheme(
            email="test@test.com",
            password="hashed_password_123",
            full_name="Тестовый Пользователь",
            phone="+79001234567",
            supplier_codes="100500",  # Строка, не число
            inn="123456789012",
            type="ФЛ",
            group="Поставщик",
            questionnaire_required=False,
            services=["service1", "service2"],
            main_user=True,
        )

    @pytest.fixture
    def mock_user(self):
        """Фикстура с мок пользователем"""
        user_id = ObjectId()
        user = User(
            login="test@test.com",
            email="test@test.com",
            phone="+79001234567",
            name="Тестовый Пользователь",
            customers=[],
            suppliers=[],
        )
        object.__setattr__(user, "id", user_id)
        return user

    @pytest.fixture
    def mock_customer(self):
        """Фикстура с мок контрагентом"""
        customer_id = ObjectId()
        customer = Customer(
            id=customer_id,
            code="100500",
            name="ООО Тест",
        )
        object.__setattr__(customer, "id", customer_id)
        return customer

    @pytest.mark.asyncio
    async def test_find_user_by_email(self, sample_user_data):
        """Тест поиска пользователя по email"""
        manager = UserDBManagerForApi(user_data=sample_user_data)
        mock_user = User(
            login="test@test.com",
            email="test@test.com",
        )

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=mock_user)

            result = await manager.find_user_by_email()

            assert result is not None
            assert result.email == "test@test.com"
            mock_engine.find_one.assert_called_once()

    @pytest.mark.asyncio
    async def test_add_customers_new_customer(self, sample_user_data, mock_user):
        """Тест добавления нового контрагента пользователю"""
        manager = UserDBManagerForApi(user_data=sample_user_data)

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            # Customer не найден, создаем нового
            mock_engine.find_one = AsyncMock(return_value=None)
            mock_engine.save = AsyncMock()

            # Создаем мок Customer с id
            new_customer = Customer(id=ObjectId(), code="100500", name="Контрагент 100500")

            async def mock_save(obj):
                if isinstance(obj, Customer):
                    object.__setattr__(obj, "id", new_customer.id)
                return obj

            mock_engine.save.side_effect = mock_save

            result = await manager.add_customers(mock_user)

            # Проверяем что customer добавлен
            assert len(result.customers) == 1
            mock_engine.save.assert_called_once()

    @pytest.mark.asyncio
    async def test_add_customers_existing_customer(self, sample_user_data, mock_user, mock_customer):
        """Тест добавления существующего контрагента"""
        manager = UserDBManagerForApi(user_data=sample_user_data)

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=mock_customer)

            result = await manager.add_customers(mock_user)

            # Проверяем что customer добавлен в список
            assert mock_customer.id in result.customers
            # save не должен вызываться т.к. customer уже существует
            mock_engine.save.assert_not_called()

    @pytest.mark.asyncio
    async def test_check_for_user_exists(self):
        """Тест проверки существующего пользователя"""
        existing_user = User(
            login="exists@test.com",
            email="exists@test.com",
        )

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=existing_user)

            with pytest.raises(ValueError, match="Пользователь с таким email уже существует"):
                await UserDBManagerForApi.check_for_user(existing_user)

    @pytest.mark.asyncio
    async def test_check_missing_user_not_found(self):
        """Тест проверки отсутствующего пользователя"""
        user = User(login="missing@test.com", email="missing@test.com")

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=None)

            with pytest.raises(ValueError, match="Пользователя с таким email не существует"):
                await UserDBManagerForApi.check_missing_user(user)

    @pytest.mark.asyncio
    async def test_create_users_success(self, sample_user_data, mock_customer):
        """Тест успешного создания пользователей"""
        manager = UserDBManagerForApi(users_data=[sample_user_data])

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            # Мокируем поиск пользователя (не найден)
            mock_engine.find_one = AsyncMock(
                side_effect=lambda model, condition: (
                    None if model == User else mock_customer if model == Customer else None
                )
            )
            mock_engine.save = AsyncMock(return_value=mock_customer)
            mock_engine.save_all = AsyncMock(return_value=[User(login="test@test.com")])

            # Мокируем TasksService
            with patch.object(manager, "_upload_user_tasks_service") as mock_tasks:
                mock_tasks.add = AsyncMock()

                result = await manager.create_users()

                assert result is not None
                assert len(result) == 1
                mock_engine.save_all.assert_called_once()
                # Проверяем что задача на выгрузку в 1С создана
                mock_tasks.add.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_users_existing_user_with_suppliers(self, sample_user_data):
        """Тест создания пользователя когда пользователь существует с поставщиками"""
        manager = UserDBManagerForApi(users_data=[sample_user_data])
        existing_user = User(
            login="test@test.com",
            email="test@test.com",
            customers=[ObjectId()],
            suppliers=[{"supplier_code": "100500"}],
        )
        # Принудительно устанавливаем id для мока
        object.__setattr__(existing_user, "id", ObjectId())

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=existing_user)

            with pytest.raises(ValueError, match="Пользователь с таким email уже существует"):
                await manager.create_users()

    @pytest.mark.asyncio
    async def test_update_user_success(self, sample_user_data, mock_user, mock_customer):
        """Тест успешного обновления пользователя"""
        manager = UserDBManagerForApi(user_data=sample_user_data)

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(
                side_effect=lambda model, condition: mock_user if model == User else mock_customer
            )
            mock_engine.save = AsyncMock(return_value=mock_user)

            # Мокируем TasksService
            with patch.object(manager, "_update_user_tasks_service") as mock_tasks:
                mock_tasks.add = AsyncMock()

                result = await manager.update_user()

                assert result is not None
                # Проверяем обновление services
                assert mock_user.services == ["service1", "service2"]
                # Проверяем установку main_user_id в Customer (должен быть login, а не id)
                assert mock_customer.main_user_id == mock_user.login
                # Проверяем что save вызван дважды: для customer и для user
                assert mock_engine.save.call_count == 2
                mock_tasks.add.assert_called_once()

    @pytest.mark.asyncio
    async def test_update_user_unset_main_user(self, mock_user, mock_customer):
        """Тест снятия статуса главного пользователя"""
        user_data = NewUserEmailScheme(
            email="test@test.com",
            password="hashed_password_123",
            full_name="Тестовый Пользователь",
            phone="+79001234567",
            supplier_codes="100500",
            inn="123456789012",
            type="ФЛ",
            group="Поставщик",
            questionnaire_required=False,
            services=["service1"],
            main_user=False,  # Снимаем статус главного пользователя
        )
        manager = UserDBManagerForApi(user_data=user_data)

        # Устанавливаем main_user_id равным логину текущего пользователя
        mock_customer.main_user_id = mock_user.login

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(
                side_effect=lambda model, condition: mock_user if model == User else mock_customer
            )
            mock_engine.save = AsyncMock(return_value=mock_user)

            # Мокируем TasksService
            with patch.object(manager, "_update_user_tasks_service") as mock_tasks:
                mock_tasks.add = AsyncMock()

                result = await manager.update_user()

                assert result is not None
                # Проверяем что main_user_id снят
                assert mock_customer.main_user_id is None
                assert mock_engine.save.call_count == 2
                mock_tasks.add.assert_called_once()


class TestRolesUserManager:
    """Тесты для RolesUserManager

    Запуск:
    pytest core/api/apps/user_managers/tests/test_user_managers.py::TestRolesUserManager -v
    """

    @pytest.fixture
    def sample_operations_data(self):
        """Фикстура с данными операций"""
        return UserAccessGroupsOperationsScheme(
            email="test@test.com",
            operations=[
                AccessGroupOperationScheme(type="add", access_group="outsourcing"),
                AccessGroupOperationScheme(type="delete", access_group="invoice"),
            ],
        )

    @pytest.fixture
    def mock_user(self):
        """Фикстура с мок пользователем"""
        user_id = ObjectId()
        user = User(
            login="test@test.com",
            email="test@test.com",
            roles=[],
        )
        object.__setattr__(user, "id", user_id)
        return user

    @pytest.mark.asyncio
    async def test_find_user_by_email_success(self):
        """Тест успешного поиска пользователя"""
        mock_user = User(login="test@test.com", email="test@test.com")

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=mock_user)

            result = await RolesUserManager.find_user_by_email("test@test.com")

            assert result is not None
            assert result.email == "test@test.com"

    @pytest.mark.asyncio
    async def test_check_missing_user_raises_error(self):
        """Тест что check_missing_user выбрасывает ошибку для None"""
        with pytest.raises(ValueError, match="Пользователя с таким email не существует"):
            RolesUserManager.check_missing_user(None)

    @pytest.mark.asyncio
    async def test_update_user_access_groups_success(self, sample_operations_data, mock_user):
        """Тест успешного обновления групп доступа"""
        manager = RolesUserManager(user_data=sample_operations_data)

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=mock_user)

            # Мокируем TasksService
            with patch.object(manager, "_update_access_groups_tasks_service") as mock_tasks:
                mock_tasks.add = AsyncMock()

                await manager.update_user_access_groups()

                # Проверяем что задача создана
                mock_tasks.add.assert_called_once()
                call_args = mock_tasks.add.call_args[0][0]
                assert call_args.user_login == mock_user.login
                assert len(call_args.access_group) == 2

    @pytest.mark.asyncio
    async def test_update_user_access_groups_user_not_found(self, sample_operations_data):
        """Тест обновления групп доступа когда пользователь не найден"""
        manager = RolesUserManager(user_data=sample_operations_data)

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=None)

            with pytest.raises(ValueError, match="Пользователя с таким email не существует"):
                await manager.update_user_access_groups()


class TestUserDBManagerUpdateUsers:
    """Тесты для метода update_users в UserDBManagerForApi

    Запуск:
    pytest core/api/apps/user_managers/tests/test_user_managers.py::TestUserDBManagerUpdateUsers -v
    """

    @pytest.fixture
    def sample_users_data(self):
        """Фикстура с данными нескольких пользователей"""
        return [
            NewUserEmailScheme(
                email=f"user{i}@test.com",
                password=f"hashed_password_{i}",
                full_name=f"User {i}",
                phone=f"+7900123456{i}",
                supplier_codes=f"10050{i}",
                inn="123456789012",
                type="ФЛ",
                group="Поставщик",
                questionnaire_required=False,
                services=[f"service{i}"],
                main_user=(i == 0),  # Первый пользователь главный
            )
            for i in range(3)
        ]

    @pytest.fixture
    def mock_users(self, sample_users_data):
        """Фикстура с мок пользователями"""
        users = []
        for i, user_data in enumerate(sample_users_data):
            user_id = ObjectId()
            user = User(
                login=user_data.email.lower(),
                email=user_data.email,
                phone=user_data.phone,
                name=f"Old Name {i}",  # Будет обновлено
                customers=[],
                suppliers=[],
            )
            object.__setattr__(user, "id", user_id)
            users.append(user)
        return users

    @pytest.fixture
    def mock_customers(self, sample_users_data):
        """Фикстура с мок контрагентами"""
        customers = []
        for i, user_data in enumerate(sample_users_data):
            customer_id = ObjectId()
            customer = Customer(
                id=customer_id,
                code=str(user_data.supplier_codes),
                name=f"Контрагент {user_data.supplier_codes}",
            )
            object.__setattr__(customer, "id", customer_id)
            customers.append(customer)
        return customers

    @pytest.mark.asyncio
    async def test_update_users_success(self, sample_users_data, mock_users, mock_customers):
        """Тест успешного массового обновления пользователей"""
        manager = UserDBManagerForApi(users_data=sample_users_data)

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:

            async def mock_find_one(model, condition):
                condition_str = str(condition)
                if model == User:
                    for user in mock_users:
                        if user.email.lower() in condition_str.lower() or user.login.lower() in condition_str.lower():
                            return user
                elif model == Customer:
                    for customer in mock_customers:
                        if customer.code in condition_str:
                            return customer
                return None

            mock_engine.find_one = AsyncMock(side_effect=mock_find_one)
            mock_engine.save_all = AsyncMock(return_value=mock_users)

            with patch.object(manager, "_update_user_tasks_service") as mock_tasks:
                mock_tasks.add = AsyncMock()

                result = await manager.update_users()

                assert result is not None
                assert len(result) == 3
                assert mock_engine.save_all.call_count == 2
                assert mock_tasks.add.call_count == 3

    @pytest.mark.asyncio
    async def test_update_users_with_main_user_changes(self, sample_users_data, mock_users, mock_customers):
        """Тест обновления статуса main_user для нескольких пользователей"""
        manager = UserDBManagerForApi(users_data=sample_users_data)

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:

            async def mock_find_one(model, condition):
                condition_str = str(condition)
                if model == User:
                    for user in mock_users:
                        if user.email.lower() in condition_str.lower() or user.login.lower() in condition_str.lower():
                            return user
                elif model == Customer:
                    for customer in mock_customers:
                        if customer.code in condition_str:
                            return customer
                return None

            mock_engine.find_one = AsyncMock(side_effect=mock_find_one)
            mock_engine.save_all = AsyncMock(return_value=mock_users)

            with patch.object(manager, "_update_user_tasks_service") as mock_tasks:
                mock_tasks.add = AsyncMock()

                await manager.update_users()

                saved_customers = mock_engine.save_all.call_args_list[0][0][0]
                assert saved_customers[0].main_user_id == mock_users[0].login

    @pytest.mark.asyncio
    async def test_update_users_without_services(self, mock_users, mock_customers):
        """Тест обновления пользователей без поля services"""
        users_data = [
            NewUserEmailScheme(
                email="user@test.com",
                password="hashed_password",
                full_name="User",
                supplier_codes="100500",
                services=None,
            )
        ]
        manager = UserDBManagerForApi(users_data=users_data)

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(
                side_effect=lambda model, cond: mock_users[0] if model == User else mock_customers[0]
            )
            mock_engine.save_all = AsyncMock(return_value=[mock_users[0]])

            with patch.object(manager, "_update_user_tasks_service") as mock_tasks:
                mock_tasks.add = AsyncMock()

                result = await manager.update_users()

                assert result is not None
                assert mock_engine.save_all.called


class TestUser1CApiManagerErrorHandling:
    """Тесты сценариев обработки ошибок для User1CApiManager

    Запуск:
    pytest core/api/apps/user_managers/tests/test_user_managers.py::TestUser1CApiManagerErrorHandling -v
    """

    @pytest.fixture
    def mock_client1c(self):
        """Фикстура с мок клиентом 1С"""
        return AsyncMock()

    @pytest.fixture
    def manager(self, mock_client1c):
        """Фикстура с экземпляром менеджера"""
        return User1CApiManager(client1c_service=mock_client1c)

    @pytest.fixture
    def mock_user(self):
        """Фикстура с мок пользователем"""
        user_id = ObjectId()
        user = User(
            id=user_id,
            login="test@test.com",
            email="test@test.com",
            name="Test User",
            UUID="test-uuid-123",
            hashed_password="hashed_pwd",
            customers=[ObjectId()],
            suppliers=[{"supplier_code": "100500"}],
        )
        object.__setattr__(user, "id", user_id)
        return user

    @pytest.mark.asyncio
    async def test_send_access_groups_to_1c_sync_no_uuid(self, manager, mock_user):
        """Тест отправки групп доступа когда у пользователя нет UUID"""
        from core.api.apps.user_managers.models import AccessGroupOperation
        from core.api.apps.user_managers.user_managers import User1CApiManagerException

        mock_user.UUID = None
        operations = [AccessGroupOperation(type="add", access_group="outsourcing")]

        with pytest.raises(User1CApiManagerException, match="has no UUID"):
            await manager.send_access_groups_to_1c_sync(mock_user, operations)

    @pytest.mark.asyncio
    async def test_send_access_groups_to_1c_sync_success(self, manager, mock_user):
        """Тест успешной отправки групп доступа в 1С"""
        from core.api.apps.user_managers.models import AccessGroupOperation

        operations = [
            AccessGroupOperation(type="add", access_group="outsourcing"),
            AccessGroupOperation(type="delete", access_group="invoice"),
        ]

        manager._client1c.put = AsyncMock(return_value={"error": 0})

        await manager.send_access_groups_to_1c_sync(mock_user, operations)

        manager._client1c.put.assert_called_once()
        call_args = manager._client1c.put.call_args
        assert f"user/{mock_user.UUID}/accessGroups" in call_args[0][0]

    @pytest.mark.asyncio
    async def test_send_access_groups_to_1c_sync_api_error(self, manager, mock_user):
        """Тест обработки ошибок когда 1С API возвращает ошибку"""
        from core.api.apps.user_managers.models import AccessGroupOperation
        from core.api.apps.user_managers.user_managers import User1CApiManagerException

        operations = [AccessGroupOperation(type="add", access_group="outsourcing")]

        manager._client1c.put = AsyncMock(return_value={"error": True, "messages": ["1C Error"]})

        with pytest.raises(User1CApiManagerException):
            await manager.send_access_groups_to_1c_sync(mock_user, operations)


class TestUserDBManagerProperties:
    """Тесты свойств UserDBManagerForApi

    Запуск:
    pytest core/api/apps/user_managers/tests/test_user_managers.py::TestUserDBManagerProperties -v
    """

    def test_user_data_property_getter(self):
        """Тест геттера свойства user_data"""
        user_data = NewUserEmailScheme(
            email="test@test.com",
            password="pwd",
            full_name="Test",
            supplier_codes="100",
        )
        manager = UserDBManagerForApi(user_data=user_data)

        assert manager.user_data == user_data
        assert manager.user_data.email == "test@test.com"

    def test_user_data_property_setter(self):
        """Тест сеттера свойства user_data"""
        manager = UserDBManagerForApi()

        new_user_data = NewUserEmailScheme(
            email="new@test.com",
            password="pwd",
            full_name="New User",
            supplier_codes="200",
        )
        manager.user_data = new_user_data

        assert manager.user_data == new_user_data
        assert manager.user_data.email == "new@test.com"

    def test_users_data_property_getter(self):
        """Тест геттера свойства users_data"""
        users_data = [NewUserEmailScheme(email="test@test.com", password="pwd", full_name="Test", supplier_codes="100")]
        manager = UserDBManagerForApi(users_data=users_data)

        assert manager.users_data == users_data
        assert len(manager.users_data) == 1

    def test_users_data_property_setter(self):
        """Тест сеттера свойства users_data"""
        manager = UserDBManagerForApi()

        new_users_data = [
            NewUserEmailScheme(email=f"user{i}@test.com", password="pwd", full_name=f"User {i}", supplier_codes="100")
            for i in range(3)
        ]
        manager.users_data = new_users_data

        assert manager.users_data == new_users_data
        assert len(manager.users_data) == 3

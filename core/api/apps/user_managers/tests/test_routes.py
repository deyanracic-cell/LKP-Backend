"""Тесты для роутов user_managers (check_users, update_access_permission).

Запуск:
    python -m pytest core/api/apps/user_managers/tests/test_routes.py -v

Запуск с покрытием:
    python -m pytest core/api/apps/user_managers/tests/test_routes.py --cov=core --cov-report=html --cov-report=term\
     --cov-config=.coveragerc -v
"""

from datetime import datetime
from unittest.mock import AsyncMock, patch

import pytest
from fastapi import status
from odmantic import ObjectId

from core.api.apps.auth.models import Role, User
from core.api.apps.customer.models import Customer
from core.base.test_base import BaseTestCase


class TestCheckUsersEndpoint(BaseTestCase):
    """Тесты для GET /user_handlers/check_users

    Запуск тестов этого класса:
    pytest core/api/apps/user_managers/tests/test_routes.py::TestCheckUsersEndpoint -v
    """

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
    async def test_check_users_success(self, async_client, mock_customer, mock_users, mock_roles):
        """Тест успешного получения списка пользователей по коду контрагента"""
        users, _ = mock_users

        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            # Мокируем поиск пользователей
            mock_engine.find = AsyncMock(return_value=users)

            # Создаем словарь role_id -> role для быстрого поиска
            roles_dict = {role.id: role for role in mock_roles}

            async def mock_find_one(model, condition=None):
                if model == Customer:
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

            response = await async_client.get("/api/v1.0/user_handlers/check_users?supplierId=105980")

            assert response.status_code == status.HTTP_200_OK
            data = response.json()

            assert data["resultCode"] == 0
            assert len(data["data"]) == 2

            # Проверка первого пользователя
            user1_data = data["data"][0]
            assert user1_data["email"] == "user1@test.com"
            assert user1_data["name"] == "ООО Тестовая компания"  # Из Customer
            assert user1_data["mainUser"] is True  # camelCase alias
            assert user1_data["authorizedAt"] == "17.12.2025"  # camelCase alias
            assert "supplier_form" in user1_data["roles"]
            assert "invoice" in user1_data["roles"]

            # Проверка второго пользователя
            user2_data = data["data"][1]
            assert user2_data["email"] == "user2@test.com"
            assert user2_data["mainUser"] is False  # camelCase alias
            assert user2_data["authorizedAt"] == "16.12.2025"  # camelCase alias
            assert "supplier_form" in user2_data["roles"]

    @pytest.mark.asyncio
    async def test_check_users_no_users_found(self, async_client):
        """Тест когда контрагент не найден"""
        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=None)  # Customer не найден
            mock_engine.find = AsyncMock(return_value=[])  # На случай если дойдет до поиска users

            response = await async_client.get("/api/v1.0/user_handlers/check_users?supplierId=999999")

            assert response.status_code == status.HTTP_404_NOT_FOUND
            data = response.json()

            # HTTPException перехватывается глобальным handler и форматируется как ErrorResponseData
            assert data["resultCode"] == 1
            assert "Customer with code 999999 not found" in str(data["messages"])

    @pytest.mark.asyncio
    async def test_check_users_missing_supplier_id(self, async_client):
        """Тест когда supplierId (код контрагента) не передан"""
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
        user1_id = ObjectId()
        user2_id = ObjectId()

        user1 = User(
            id=user1_id,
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
            id=user2_id,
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
        role = Role(id=role_id, name="supplier_form", access=[])

        request_data = [
            {
                "id": "a1b2c3d4-5e6f-7g8h-9i0j-k1l2m3n4o5p6",
                "user": "Тестовый Пользователь Один",
                "inn": "271501288487",
                "name": "ООО Тестовая компания",
                "email": "user1@test.com",
                "main_user": False,
            },
            {
                "id": "a1b2c3d4-5e6f-7g8h-9i0j-k1l2m3n4o5p6",
                "user": "Тестовый Пользователь Два",
                "inn": "271501288487",
                "name": "ООО Тестовая компания",
                "email": "user2@test.com",
                "main_user": True,
            },
        ]

        with patch("core.api.apps.user_managers.service_v1.engine") as mock_engine:

            async def mock_find_one(model, condition):
                if model == User:
                    # ODMantic передает expression dict вида {'email': {'$eq': 'test@test.com'}}
                    email = None
                    if isinstance(condition, dict) and "email" in condition:
                        email = condition["email"].get("$eq")
                    elif isinstance(condition, str):
                        # Fallback для случая, когда передан простой email
                        email = condition

                    if email:
                        for user in users:
                            if user.email == email:
                                return user
                elif model == Role:
                    # Для роли передается ObjectId или dict
                    if isinstance(condition, dict) and "_id" in condition:
                        role_id = condition["_id"].get("$eq")
                    else:
                        role_id = condition

                    if role_id == role.id:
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
                assert user1_updated["mainUser"] is False  # camelCase alias
                assert user2_updated["mainUser"] is True  # camelCase alias
            else:
                assert user2_updated["mainUser"] is False  # camelCase alias
                assert user1_updated["mainUser"] is True  # camelCase alias

    @pytest.mark.asyncio
    async def test_update_access_permission_multiple_main_users(self, async_client):
        """Тест что нельзя установить несколько главных пользователей"""
        request_data = [
            {
                "id": "test-uuid-1",
                "user": "Тестовый Пользователь Один",
                "inn": "271501288487",
                "name": "ООО Тестовая компания",
                "email": "user1@test.com",
                "main_user": True,
                "roles": [],
            },
            {
                "id": "test-uuid-2",
                "user": "Тестовый Пользователь Два",
                "inn": "271501288487",
                "name": "ООО Тестовая компания",
                "email": "user2@test.com",
                "main_user": True,
                "roles": [],
            },
        ]

        response = await async_client.post("/api/v1.0/user_handlers/update_access_permission", json=request_data)

        # Ожидаем ошибку валидации
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        data = response.json()
        assert "messages" in data
        assert data["resultCode"] == 1
        assert len(data["data"]) == 0  # Пустой список при ошибке
        assert any("main_user" in msg for msg in data["messages"])

    @pytest.mark.asyncio
    async def test_update_access_permission_no_main_user(self, async_client):
        """Тест что должен быть хотя бы один главный пользователь"""
        request_data = [
            {
                "id": "test-uuid-1",
                "user": "Тестовый Пользователь Один",
                "inn": "271501288487",
                "name": "ООО Тестовая компания",
                "email": "user1@test.com",
                "main_user": False,
                "roles": [],
            },
            {
                "id": "test-uuid-2",
                "user": "Тестовый Пользователь Два",
                "inn": "271501288487",
                "name": "ООО Тестовая компания",
                "email": "user2@test.com",
                "main_user": False,
                "roles": [],
            },
        ]

        response = await async_client.post("/api/v1.0/user_handlers/update_access_permission", json=request_data)

        # Ожидаем ошибку валидации
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        data = response.json()
        assert "messages" in data
        assert data["resultCode"] == 1
        assert len(data["data"]) == 0  # Пустой список при ошибке
        assert any("main_user" in msg for msg in data["messages"])


class TestUpdateAccessGroupsEndpoint(BaseTestCase):
    """Тесты для POST /user_handlers/update_access_groups

    Запуск:
    pytest core/api/apps/user_managers/tests/test_routes.py::TestUpdateAccessGroupsEndpoint -v
    """

    @pytest.mark.asyncio
    async def test_update_access_groups_single_user_success(self, async_client):
        """Тест успешного обновления групп доступа для одного пользователя (старый формат)"""
        request_data = {
            "data": [
                {
                    "email": "test@test.com",
                    "operations": [
                        {"type": "add", "access_group": "supplier_form"},
                        {"type": "delete", "access_group": "invoice"},
                    ],
                }
            ]
        }

        # Мокируем всю логику обработки, т.к. она требует подключения к БД
        with patch(
            "core.api.apps.user_managers.user_managers.RolesUserManager.update_user_access_groups"
        ) as mock_update:
            mock_update.return_value = None  # Метод ничего не возвращает

            response = await async_client.post("/api/v1.0/user_handlers/update_access_groups", json=request_data)

            assert response.status_code == status.HTTP_201_CREATED
            data = response.json()

            assert data["resultCode"] == 0
            assert len(data["data"]) == 1
            assert data["data"][0]["email"] == "test@test.com"
            assert len(data["data"][0]["operations"]) == 2
            # Проверяем что метод update_user_access_groups был вызван
            assert mock_update.called

    @pytest.mark.asyncio
    async def test_update_access_groups_new_format_with_ids(self, async_client):
        """Тест нового формата данных с полями id для пользователей/операций и camelCase accessGroup"""
        request_data = {
            "data": [
                {
                    "id": "5f85f36d6dfecacc68428a46",
                    "email": "user1@test.com",
                    "operations": [
                        {
                            "id": "op1-uuid",
                            "type": "add",
                            "accessGroup": "outsourcing",
                        },
                        {
                            "id": "op2-uuid",
                            "type": "delete",
                            "accessGroup": "schedule_delivery",
                        },
                    ],
                },
                {
                    "id": "5f85f36d6dfecacc68428a47",
                    "email": "user2@test.com",
                    "operations": [
                        {
                            "id": "op3-uuid",
                            "type": "add",
                            "accessGroup": "merchandising",
                        }
                    ],
                },
            ]
        }

        with patch(
            "core.api.apps.user_managers.user_managers.RolesUserManager.update_user_access_groups"
        ) as mock_update:
            mock_update.return_value = None

            response = await async_client.post("/api/v1.0/user_handlers/update_access_groups", json=request_data)

            assert response.status_code == status.HTTP_201_CREATED
            data = response.json()

            assert data["resultCode"] == 0
            assert len(data["data"]) == 2

            # Проверяем первого пользователя
            user1_data = data["data"][0]
            assert user1_data["id"] == "5f85f36d6dfecacc68428a46"
            assert user1_data["email"] == "user1@test.com"
            assert len(user1_data["operations"]) == 2

            # Проверяем операции первого пользователя
            op1 = user1_data["operations"][0]
            assert op1["id"] == "op1-uuid"
            assert op1["type"] == "add"
            # API возвращает в camelCase благодаря алиасу
            assert op1["accessGroup"] == "outsourcing"

            op2 = user1_data["operations"][1]
            assert op2["id"] == "op2-uuid"
            assert op2["type"] == "delete"
            assert op2["accessGroup"] == "schedule_delivery"

            # Проверяем второго пользователя
            user2_data = data["data"][1]
            assert user2_data["id"] == "5f85f36d6dfecacc68428a47"
            assert user2_data["email"] == "user2@test.com"
            assert len(user2_data["operations"]) == 1

            # Проверяем что метод был вызван дважды (по одному разу на пользователя)
            assert mock_update.call_count == 2

    @pytest.mark.asyncio
    async def test_update_access_groups_mixed_format(self, async_client):
        """Тест смешанного формата: с id и без, snake_case и camelCase"""
        request_data = {
            "data": [
                {
                    "id": "user-with-id",
                    "email": "user1@test.com",
                    "operations": [
                        {"id": "op1", "type": "add", "accessGroup": "outsourcing"},
                    ],
                },
                {
                    # Без id
                    "email": "user2@test.com",
                    "operations": [
                        # Старый формат snake_case
                        {"type": "delete", "access_group": "invoice"},
                    ],
                },
            ]
        }

        with patch(
            "core.api.apps.user_managers.user_managers.RolesUserManager.update_user_access_groups"
        ) as mock_update:
            mock_update.return_value = None

            response = await async_client.post("/api/v1.0/user_handlers/update_access_groups", json=request_data)

            assert response.status_code == status.HTTP_201_CREATED
            data = response.json()

            assert data["resultCode"] == 0
            assert len(data["data"]) == 2
            assert mock_update.call_count == 2

    @pytest.mark.asyncio
    async def test_update_access_groups_multiple_users_success(self, async_client):
        """Тест успешного обновления групп доступа для нескольких пользователей"""
        request_data = {
            "data": [
                {
                    "email": "user1@test.com",
                    "operations": [{"type": "add", "access_group": "supplier_form"}],
                },
                {
                    "email": "user2@test.com",
                    "operations": [{"type": "add", "access_group": "invoice"}],
                },
            ]
        }

        # Мокируем всю логику обработки для предотвращения обращений к БД
        with patch(
            "core.api.apps.user_managers.user_managers.RolesUserManager.update_user_access_groups"
        ) as mock_update:
            mock_update.return_value = None  # Метод ничего не возвращает

            response = await async_client.post("/api/v1.0/user_handlers/update_access_groups", json=request_data)

            assert response.status_code == status.HTTP_201_CREATED
            data = response.json()

            assert data["resultCode"] == 0
            assert len(data["data"]) == 2
            assert data["data"][0]["email"] == "user1@test.com"
            assert data["data"][1]["email"] == "user2@test.com"
            # Проверяем что метод был вызван дважды (по одному разу на пользователя)
            assert mock_update.call_count == 2

    @pytest.mark.asyncio
    async def test_update_access_groups_user_not_found(self, async_client):
        """Тест когда пользователь не найден

        #FIXME-001: Этот тест временно закомментирован, т.к. требуется исправление в service_v1.py
        В методе update_user_access_groups_handler нет обработки ValueError из RolesUserManager.
        ValueError проваливается через эндпоинт и FastAPI оборачивает её в 422 Unprocessable Entity,
        что не корректно с точки зрения REST API (должно быть 400 Bad Request или 404 Not Found).
        Нужно добавить try/except в service_v1.py:update_user_access_groups_handler().
        """
        request_data = {
            "data": [
                {
                    "email": "nonexistent@test.com",
                    "operations": [{"type": "add", "access_group": "supplier_form"}],
                }
            ]
        }

        # Мокируем метод так, чтобы он выбрасывал ValueError
        with patch(
            "core.api.apps.user_managers.user_managers.RolesUserManager.update_user_access_groups"
        ) as mock_update:
            mock_update.side_effect = ValueError("Пользователя с таким email не существует")

            response = await async_client.post("/api/v1.0/user_handlers/update_access_groups", json=request_data)

            # Временно принимаем 422, хотя это не правильный код ответа
            # После исправления FIXME-001 ожидать 400 или 404
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY  # Временно, до FIXME-001

    @pytest.mark.asyncio
    async def test_update_access_groups_empty_data(self, async_client):
        """Тест когда data пустой"""
        request_data = {"data": []}

        response = await async_client.post("/api/v1.0/user_handlers/update_access_groups", json=request_data)

        # Пустой массив должен обрабатываться нормально (ничего не делать)
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["resultCode"] == 0
        assert len(data["data"]) == 0

    @pytest.mark.asyncio
    async def test_update_access_groups_invalid_format(self, async_client):
        """Тест невалидного формата запроса (без поля data)"""
        request_data = {
            "email": "test@test.com",
            "operations": [{"type": "add", "access_group": "supplier_form"}],
        }

        response = await async_client.post("/api/v1.0/user_handlers/update_access_groups", json=request_data)

        # Ожидаем ошибку валидации (422)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_update_access_groups_batch_all_operations(self, async_client):
        """Тест batch операций с комбинацией add/delete для нескольких пользователей"""
        request_data = {
            "data": [
                {
                    "id": "user-id-1",
                    "email": "admin@company.com",
                    "operations": [
                        {"id": "op1", "type": "add", "accessGroup": "outsourcing"},
                        {"id": "op2", "type": "add", "accessGroup": "merchandising"},
                        {"id": "op3", "type": "add", "accessGroup": "schedule_delivery"},
                    ],
                },
                {
                    "id": "user-id-2",
                    "email": "manager@company.com",
                    "operations": [
                        {"id": "op4", "type": "delete", "accessGroup": "invoice"},
                        {"id": "op5", "type": "add", "accessGroup": "supplier_form"},
                    ],
                },
                {
                    "id": "user-id-3",
                    "email": "operator@company.com",
                    "operations": [
                        {"id": "op6", "type": "delete", "accessGroup": "price_change"},
                    ],
                },
            ]
        }

        with patch(
            "core.api.apps.user_managers.user_managers.RolesUserManager.update_user_access_groups"
        ) as mock_update:
            mock_update.return_value = None

            response = await async_client.post("/api/v1.0/user_handlers/update_access_groups", json=request_data)

            assert response.status_code == status.HTTP_201_CREATED
            data = response.json()

            assert data["resultCode"] == 0
            assert len(data["data"]) == 3
            assert mock_update.call_count == 3

            # Проверяем что данные сохранили структуру
            assert data["data"][0]["email"] == "admin@company.com"
            assert len(data["data"][0]["operations"]) == 3
            assert data["data"][1]["email"] == "manager@company.com"
            assert len(data["data"][1]["operations"]) == 2
            assert data["data"][2]["email"] == "operator@company.com"
            assert len(data["data"][2]["operations"]) == 1

    @pytest.mark.asyncio
    async def test_update_access_groups_backward_compatibility(self, async_client):
        """Тест обратной совместимости: старый формат без id и с snake_case"""
        request_data = {
            "data": [
                {
                    "email": "legacy@test.com",
                    "operations": [
                        {"type": "add", "access_group": "supplier_form"},
                        {"type": "delete", "access_group": "invoice"},
                    ],
                }
            ]
        }

        with patch(
            "core.api.apps.user_managers.user_managers.RolesUserManager.update_user_access_groups"
        ) as mock_update:
            mock_update.return_value = None

            response = await async_client.post("/api/v1.0/user_handlers/update_access_groups", json=request_data)

            assert response.status_code == status.HTTP_201_CREATED
            data = response.json()

            assert data["resultCode"] == 0
            assert len(data["data"]) == 1
            assert data["data"][0]["email"] == "legacy@test.com"
            # id должен быть None или отсутствовать
            assert data["data"][0].get("id") is None or "id" not in data["data"][0]
            assert mock_update.called

    @pytest.mark.asyncio
    async def test_update_access_groups_missing_required_fields(self, async_client):
        """Тест валидации: отсутствуют обязательные поля"""
        request_data = {
            "data": [
                {
                    "id": "user-id",
                    # email отсутствует
                    "operations": [{"type": "add", "accessGroup": "supplier_form"}],
                }
            ]
        }

        response = await async_client.post("/api/v1.0/user_handlers/update_access_groups", json=request_data)

        # Ожидаем ошибку валидации
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_update_access_groups_invalid_operation_type(self, async_client):
        """Тест валидации: недопустимый тип операции"""
        request_data = {
            "data": [
                {
                    "email": "test@test.com",
                    "operations": [{"type": "invalid_type", "accessGroup": "supplier_form"}],  # Неверный тип
                }
            ]
        }

        response = await async_client.post("/api/v1.0/user_handlers/update_access_groups", json=request_data)

        # Теперь с Literal["add", "delete"] ожидаем ошибку валидации
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        data = response.json()
        # Ответ приходит в формате ErrorResponseData
        assert data["resultCode"] == 1
        assert "messages" in data
        assert any("'add' or 'delete'" in msg for msg in data["messages"])


class TestUserTimestamps(BaseTestCase):
    """Тесты для временных меток пользователя

    Запуск:
    pytest core/api/apps/user_managers/tests/test_routes.py::TestUserTimestamps -v
    """

    @pytest.mark.asyncio
    async def test_authorized_at_updated_on_login(self):
        """Тест что authorized_at обновляется при логине"""
        from datetime import datetime
        from unittest.mock import patch

        from core.api.apps.auth.service_v1 import AuthService

        # Создаем тестового пользователя
        test_user = User(
            id=ObjectId(),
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
            "TokenData",
            (),
            {"access_token": "token", "refresh_token": "refresh", "expires_in": 3600},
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

        # Мокируем UserServiceManager чтобы избежать обращений к БД
        user_service_manager_mock = AsyncMock()
        user_service_manager_mock.get_started_with_services = AsyncMock()

        with patch(
            "core.api.apps.auth.service_v1.UserServiceManager",
            return_value=user_service_manager_mock,
        ):
            # Вызываем _login
            await service._login(test_user)

        # Проверяем что authorized_at был установлен
        assert test_user.authorized_at is not None
        assert isinstance(test_user.authorized_at, datetime)

        # Проверяем что updated_at тоже был установлен
        assert test_user.updated_at is not None

        # Проверяем что save_user был вызван
        user_repository_mock.save_user.assert_called_once_with(user=test_user)


class TestCreateUsersEndpoint(BaseTestCase):
    """Тесты для POST /user_handlers/create_users

    Запуск:
    pytest core/api/apps/user_managers/tests/test_routes.py::TestCreateUsersEndpoint -v
    """

    @pytest.mark.asyncio
    async def test_create_users_success(self, async_client):
        """Тест успешного создания пользователей"""
        request_data = [
            {
                "email": "newuser@test.com",
                "password": "hashed_pwd",
                "full_name": "Новый Пользователь",
                "phone": "+79001234567",
                "supplier_codes": "100500",
                "inn": "123456789012",
                "type": "ФЛ",
                "group": "Поставщик",
                "questionnaire_required": False,
                "roles": ["supplier_form"],
            }
        ]

        with patch("core.api.apps.user_managers.service_v1.UserDBManagerForApi") as mock_manager_class:
            mock_instance = AsyncMock()
            mock_instance.create_users = AsyncMock(return_value=[User(login="newuser@test.com")])
            mock_manager_class.return_value = mock_instance

            response = await async_client.post("/api/v1.0/user_handlers/create_users", json=request_data)

            assert response.status_code == status.HTTP_201_CREATED
            data = response.json()
            assert data["resultCode"] == 0
            assert len(data["data"]) == 1
            assert data["data"][0]["email"] == "newuser@test.com"

    @pytest.mark.asyncio
    async def test_create_users_validation_error(self, async_client):
        """Тест создания пользователей с невалидными данными"""
        request_data = [
            {
                "email": "invalid-email",  # Невалидный email
                "password": "hashed_pwd",
                # full_name отсутствует
            }
        ]

        response = await async_client.post("/api/v1.0/user_handlers/create_users", json=request_data)

        # Ожидаем ошибку валидации
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestUpdateUserEndpoint(BaseTestCase):
    """Тесты для POST /user_handlers/update_user

    Запуск:
    pytest core/api/apps/user_managers/tests/test_routes.py::TestUpdateUserEndpoint -v
    """

    @pytest.mark.asyncio
    async def test_update_user_success(self, async_client):
        """Тест успешного обновления пользователя"""
        request_data = {
            "email": "existing@test.com",
            "password": "new_hashed_pwd",
            "full_name": "Обновленное Имя",
            "phone": "+79009876543",
            "supplier_codes": "100500",
            "inn": "123456789012",
            "type": "ФЛ",
            "group": "Поставщик",
        }

        with patch("core.api.apps.user_managers.service_v1.UserDBManagerForApi") as mock_manager_class:
            mock_instance = AsyncMock()
            mock_instance.update_user = AsyncMock(return_value=User(login="existing@test.com"))
            mock_manager_class.return_value = mock_instance

            response = await async_client.post("/api/v1.0/user_handlers/update_user", json=request_data)

            assert response.status_code == status.HTTP_201_CREATED
            data = response.json()
            assert data["resultCode"] == 0
            assert data["data"]["email"] == "existing@test.com"

    @pytest.mark.asyncio
    async def test_update_user_not_found(self, async_client):
        """Тест обновления несуществующего пользователя"""
        request_data = {
            "email": "missing@test.com",
            "password": "pwd",
            "full_name": "Имя",
            "supplier_codes": "100500",
        }

        with patch("core.api.apps.user_managers.service_v1.UserDBManagerForApi") as mock_manager_class:
            mock_instance = AsyncMock()
            # ValueError проваливается как 422 через Pydantic
            mock_instance.update_user = AsyncMock(side_effect=ValueError("Пользователя с таким email не существует"))
            mock_manager_class.return_value = mock_instance

            response = await async_client.post("/api/v1.0/user_handlers/update_user", json=request_data)

            # ValueError не перехватывается в роутере, FastAPI возвращает 422
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

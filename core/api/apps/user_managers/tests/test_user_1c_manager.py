"""Тесты для User1CApiManager из user_managers.py.

Запуск:
    python -m pytest core/api/apps/user_managers/tests/test_user_1c_manager.py -v

Запуск с покрытием:
    python -m pytest core/api/apps/user_managers/tests/test_user_1c_manager.py --cov=core/api/apps/user_managers\
     --cov-report=html --cov-report=term --cov-config=.coveragerc -v
"""

from unittest.mock import AsyncMock, patch

import pytest
from odmantic import ObjectId

from core.api.apps.auth.models import User
from core.api.apps.user_managers.user_managers import User1CApiManager, User1CApiManagerException
from core.srv.services.tasks.exceptions import OutdatedTaskException
from core.srv.services.tasks.models import UpdateAccessGroupIn1CTaskData, UploadUserTo1CTaskData


class TestUser1CApiManager:
    """Тесты для User1CApiManager

    Запуск:
    pytest core/api/apps/user_managers/tests/test_user_1c_manager.py::TestUser1CApiManager -v
    """

    @pytest.fixture
    def mock_client1c(self):
        """Фикстура с мок 1C клиентом"""
        return AsyncMock()

    @pytest.fixture
    def manager(self, mock_client1c):
        """Фикстура с менеджером"""
        return User1CApiManager(client1c_service=mock_client1c)

    @pytest.fixture
    def mock_user_with_customers(self):
        """Фикстура с пользователем и контрагентами"""
        user_id = ObjectId()
        customer_id = ObjectId()
        user = User(
            id=user_id,
            login="test@test.com",
            email="test@test.com",
            name="Тестовый Пользователь",
            UUID="test-uuid-123",
            hashed_password="hashed_pwd",
            customers=[customer_id],
            suppliers=[{"supplier_code": "100500", "value": "ООО Тест"}],
        )
        object.__setattr__(user, "id", user_id)
        return user

    @pytest.mark.asyncio
    async def test_generate_supplier_codes_with_customers(self, mock_user_with_customers):
        """Тест генерации кодов поставщиков через Customer"""
        with patch("core.srv.func.customer_helpers.get_user_customer_codes") as mock_get_codes:
            mock_get_codes.return_value = ["100500", "200600"]

            result = await User1CApiManager._generate_supplier_codes(mock_user_with_customers)

            assert result == ["100500", "200600"]
            mock_get_codes.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_supplier_codes_fallback_to_suppliers(self, mock_user_with_customers):
        """Тест fallback на suppliers когда Customer недоступен"""
        with patch("core.srv.func.customer_helpers.get_user_customer_codes") as mock_get_codes:
            mock_get_codes.side_effect = Exception("Customer service unavailable")

            result = await User1CApiManager._generate_supplier_codes(mock_user_with_customers)

            # Должен использовать suppliers как fallback
            assert result == ["100500"]

    @pytest.mark.asyncio
    async def test_generate_supplier_codes_no_suppliers(self):
        """Тест когда нет suppliers"""
        user = User(
            login="test@test.com",
            email="test@test.com",
            customers=[],
            suppliers=[],
        )

        with patch("core.srv.func.customer_helpers.get_user_customer_codes") as mock_get_codes:
            mock_get_codes.return_value = None

            result = await User1CApiManager._generate_supplier_codes(user)

            assert result is None

    @pytest.mark.asyncio
    async def test_generate_supplier_codes_missing_code(self):
        """Тест когда supplier_code отсутствует"""
        user = User(
            login="test@test.com",
            email="test@test.com",
            suppliers=[{"value": "ООО Тест"}],  # Нет supplier_code
        )

        with patch("core.srv.func.customer_helpers.get_user_customer_codes") as mock_get_codes:
            mock_get_codes.return_value = None

            with pytest.raises(User1CApiManagerException, match="Отсутствует supplier_code"):
                await User1CApiManager._generate_supplier_codes(user)

    @pytest.mark.asyncio
    async def test_generate_data_to_send_on_creation(self, mock_user_with_customers):
        """Тест формирования данных для создания в 1С"""
        with patch("core.srv.func.customer_helpers.get_user_customer_codes") as mock_get_codes:
            mock_get_codes.return_value = ["100500"]

            result = await User1CApiManager._generate_data_to_send_on_creation(mock_user_with_customers)

            assert result.supplier_codes == ["100500"]
            assert result.password == "hashed_pwd"
            assert result.full_name == "Тестовый Пользователь"
            assert result.email == "test@test.com"

    @pytest.mark.asyncio
    async def test_generate_data_to_send_on_update(self, mock_user_with_customers):
        """Тест формирования данных для обновления в 1С"""
        with patch("core.srv.func.customer_helpers.get_user_customer_codes") as mock_get_codes:
            mock_get_codes.return_value = ["100500"]

            result = await User1CApiManager._generate_data_to_send_on_update(mock_user_with_customers)

            assert result.supplier_codes == ["100500"]
            assert result.password == "hashed_pwd"
            assert result.full_name == "Тестовый Пользователь"

    @pytest.mark.asyncio
    async def test_get_user_by_task_success(self, mock_user_with_customers):
        """Тест успешного получения пользователя по задаче"""
        task = type("Task", (), {"data": UploadUserTo1CTaskData(user_login="test@test.com")})()

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=mock_user_with_customers)

            result = await User1CApiManager._get_user_by_task(task)

            assert result is not None
            assert result.login == "test@test.com"

    @pytest.mark.asyncio
    async def test_get_user_by_task_user_not_found(self):
        """Тест когда пользователь не найден по задаче"""
        task = type("Task", (), {"data": UploadUserTo1CTaskData(user_login="missing@test.com")})()

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=None)

            with pytest.raises(OutdatedTaskException):
                await User1CApiManager._get_user_by_task(task)

    @pytest.mark.asyncio
    async def test_create_users_in_1c_success(self, manager, mock_user_with_customers):
        """Тест успешного создания пользователей в 1С"""
        task = type("Task", (), {"data": UploadUserTo1CTaskData(user_login="test@test.com")})()

        with (
            patch.object(manager, "_upload_user_tasks_service") as mock_upload_service,
            patch("core.api.apps.user_managers.user_managers.engine") as mock_engine,
            patch("core.srv.func.customer_helpers.get_user_customer_codes") as mock_get_codes,
        ):
            mock_upload_service.get_tasks = AsyncMock(return_value=[task])
            mock_upload_service.delete = AsyncMock()
            mock_engine.find_one = AsyncMock(return_value=mock_user_with_customers)
            mock_engine.save = AsyncMock()
            mock_get_codes.return_value = ["100500"]

            manager._client1c.post = AsyncMock(return_value={"error": 0, "guid": "new-guid-123"})

            await manager.create_users_in_1c()

            # Проверяем что задача удалена
            mock_upload_service.delete.assert_called_once()
            # Проверяем что UUID установлен
            mock_engine.save.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_users_in_1c_missing_suppliers(self, manager, mock_user_with_customers):
        """Тест создания когда нет поставщиков"""
        task = type("Task", (), {"data": UploadUserTo1CTaskData(user_login="test@test.com")})()

        with (
            patch.object(manager, "_upload_user_tasks_service") as mock_upload_service,
            patch("core.api.apps.user_managers.user_managers.engine") as mock_engine,
            patch("core.srv.func.customer_helpers.get_user_customer_codes") as mock_get_codes,
        ):
            mock_upload_service.get_tasks = AsyncMock(return_value=[task])
            mock_engine.find_one = AsyncMock(return_value=mock_user_with_customers)
            mock_get_codes.return_value = None

            await manager.create_users_in_1c()

            # Ошибка логируется, но задача не прерывается
            # Задача НЕ должна удаляться при ошибке валидации
            mock_upload_service.delete.assert_not_called()

    @pytest.mark.asyncio
    async def test_create_users_in_1c_outdated_task(self, manager):
        """Тест обработки устаревшей задачи"""
        task = type("Task", (), {"data": UploadUserTo1CTaskData(user_login="deleted@test.com")})()

        with (
            patch.object(manager, "_upload_user_tasks_service") as mock_upload_service,
            patch("core.api.apps.user_managers.user_managers.engine") as mock_engine,
        ):
            mock_upload_service.get_tasks = AsyncMock(return_value=[task])
            mock_upload_service.delete = AsyncMock()
            mock_engine.find_one = AsyncMock(return_value=None)  # Пользователь удален

            await manager.create_users_in_1c()

            # Устаревшая задача должна быть удалена
            mock_upload_service.delete.assert_called_once_with(task)

    @pytest.mark.asyncio
    async def test_update_users_in_1c_success(self, manager, mock_user_with_customers):
        """Тест успешного обновления пользователей в 1С"""
        task = type("Task", (), {"data": UploadUserTo1CTaskData(user_login="test@test.com")})()

        with (
            patch.object(manager, "_update_user_tasks_service") as mock_update_service,
            patch("core.api.apps.user_managers.user_managers.engine") as mock_engine,
            patch("core.srv.func.customer_helpers.get_user_customer_codes") as mock_get_codes,
        ):
            mock_update_service.get_tasks = AsyncMock(return_value=[task])
            mock_update_service.delete = AsyncMock()
            mock_engine.find_one = AsyncMock(return_value=mock_user_with_customers)
            mock_get_codes.return_value = ["100500"]

            manager._client1c.put = AsyncMock(return_value={"error": 0})

            await manager.update_users_in_1c()

            # Проверяем что задача удалена
            mock_update_service.delete.assert_called_once()
            # Проверяем что PUT вызван с правильным URL
            manager._client1c.put.assert_called_once()

    @pytest.mark.asyncio
    async def test_update_access_group_user_in_1c_success(self, manager, mock_user_with_customers):
        """Тест успешного обновления групп доступа в 1С"""
        from core.api.apps.user_managers.models import AccessGroupOperation

        task = type(
            "Task",
            (),
            {
                "data": UpdateAccessGroupIn1CTaskData(
                    user_login="test@test.com",
                    access_group=[
                        AccessGroupOperation(type="add", access_group="outsourcing"),
                        AccessGroupOperation(type="delete", access_group="invoice"),
                    ],
                )
            },
        )()

        with (
            patch.object(manager, "_update_access_groups_tasks_service") as mock_access_service,
            patch.object(manager, "_update_user_tasks_service") as mock_update_service,
            patch("core.api.apps.user_managers.user_managers.engine") as mock_engine,
        ):
            mock_access_service.get_tasks = AsyncMock(return_value=[task])
            mock_update_service.delete = AsyncMock()
            mock_engine.find_one = AsyncMock(return_value=mock_user_with_customers)

            manager._client1c.put = AsyncMock(return_value={"error": 0})

            await manager.update_access_group_user_in_1c()

            # Проверяем что PUT вызван с правильными данными
            manager._client1c.put.assert_called_once()
            call_args = manager._client1c.put.call_args
            assert "accessGroups" in call_args[0][0]
            # Проверяем что задача удалена (используется _update_user_tasks_service, не _update_access_groups)
            mock_update_service.delete.assert_called_once()

    @pytest.mark.asyncio
    async def test_start_work_cycle(self, manager):
        """Тест полного цикла обработки задач"""
        with (
            patch.object(manager, "create_users_in_1c") as mock_create,
            patch.object(manager, "update_users_in_1c") as mock_update,
            patch.object(manager, "update_access_group_user_in_1c") as mock_access,
        ):
            mock_create.return_value = None
            mock_update.return_value = None
            mock_access.return_value = None

            await manager.start_work_cycle()

            # Проверяем что все три метода вызваны
            mock_create.assert_called_once()
            mock_update.assert_called_once()
            mock_access.assert_called_once()

    @pytest.mark.asyncio
    async def test_set_guid_in_user(self, mock_user_with_customers):
        """Тест установки GUID пользователю"""
        res = {"guid": "new-guid-from-1c"}

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            mock_engine.save = AsyncMock()

            await User1CApiManager._set_guid_in_user(res, mock_user_with_customers)

            assert mock_user_with_customers.UUID == "new-guid-from-1c"
            mock_engine.save.assert_called_once()

    @pytest.mark.asyncio
    async def test_set_guid_in_user_no_guid(self, mock_user_with_customers):
        """Тест когда GUID отсутствует в ответе"""
        res = {"error": 0}  # Нет guid

        with patch("core.api.apps.user_managers.user_managers.engine") as mock_engine:
            mock_engine.save = AsyncMock()

            await User1CApiManager._set_guid_in_user(res, mock_user_with_customers)

            # save не должен вызываться
            mock_engine.save.assert_not_called()

    def test_error_handler_invalid_type(self):
        """Тест обработки ошибки когда res не dict"""
        with pytest.raises(User1CApiManagerException, match="Из 1с получены данные неверного типа"):
            User1CApiManager._error_handler("invalid response")

    def test_error_handler_with_error_flag(self):
        """Тест обработки ошибки когда error=True"""
        res = {"error": True, "messages": ["Ошибка 1С"]}

        with pytest.raises(User1CApiManagerException):
            User1CApiManager._error_handler(res)

    def test_error_handler_success(self):
        """Тест что error_handler не выбрасывает исключение при успехе"""
        res = {"error": 0, "data": "success"}

        # Не должно выбросить исключение
        User1CApiManager._error_handler(res)

    @pytest.mark.asyncio
    async def test_create_users_in_1c_api_error(self, manager, mock_user_with_customers):
        """Тест обработки ошибки API 1С при создании"""
        task = type("Task", (), {"data": UploadUserTo1CTaskData(user_login="test@test.com")})()

        with (
            patch.object(manager, "_upload_user_tasks_service") as mock_upload_service,
            patch("core.api.apps.user_managers.user_managers.engine") as mock_engine,
            patch("core.srv.func.customer_helpers.get_user_customer_codes") as mock_get_codes,
        ):
            mock_upload_service.get_tasks = AsyncMock(return_value=[task])
            mock_upload_service.delete = AsyncMock()
            mock_engine.find_one = AsyncMock(return_value=mock_user_with_customers)
            mock_get_codes.return_value = ["100500"]

            # API 1С возвращает ошибку
            manager._client1c.post = AsyncMock(return_value={"error": True, "messages": ["Ошибка 1С"]})

            await manager.create_users_in_1c()

            # Задача НЕ должна удаляться при ошибке API
            mock_upload_service.delete.assert_not_called()

    @pytest.mark.asyncio
    async def test_update_users_in_1c_api_error(self, manager, mock_user_with_customers):
        """Тест обработки ошибки API 1С при обновлении"""
        task = type("Task", (), {"data": UploadUserTo1CTaskData(user_login="test@test.com")})()

        with (
            patch.object(manager, "_update_user_tasks_service") as mock_update_service,
            patch("core.api.apps.user_managers.user_managers.engine") as mock_engine,
            patch("core.srv.func.customer_helpers.get_user_customer_codes") as mock_get_codes,
        ):
            mock_update_service.get_tasks = AsyncMock(return_value=[task])
            mock_update_service.delete = AsyncMock()
            mock_engine.find_one = AsyncMock(return_value=mock_user_with_customers)
            mock_get_codes.return_value = ["100500"]

            # API 1С возвращает ошибку
            manager._client1c.put = AsyncMock(return_value={"error": True, "messages": ["Ошибка обновления"]})

            await manager.update_users_in_1c()

            # Задача НЕ должна удаляться при ошибке API
            mock_update_service.delete.assert_not_called()

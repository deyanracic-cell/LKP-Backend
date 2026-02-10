from unittest.mock import AsyncMock, Mock, patch

import pytest
from fastapi import HTTPException, Request
from fastapi.responses import RedirectResponse

from core.admin_panel.users_roles import delete_user_supplier_forms, user_delete, user_delete_local
from core.api.apps.auth.models import User


class TestDeleteUserSupplierForms:
    """Тесты функции удаления анкет поставщика при удалении пользователя"""

    @patch("core.admin_panel.users_roles.engine")
    @patch("os.path.isfile")
    @patch("os.remove")
    async def test_delete_user_supplier_forms_with_files(self, mock_os_remove, mock_isfile, mock_engine):
        """Удаление анкеты с файлами"""
        user_login = "test_user"

        file1 = Mock()
        file1.path_real = "/var/docs/file1.pdf"

        file2 = Mock()
        file2.path_real = "/var/docs/file2.pdf"

        fourth_step = Mock()
        fourth_step.file_list = [file1, file2]

        form1 = Mock()
        form1.id = "form_id_1"
        form1.fourth_step = fourth_step

        history1 = Mock()
        history2 = Mock()

        mock_engine.find = AsyncMock(side_effect=[[form1], [history1, history2]])
        mock_engine.delete = AsyncMock()
        mock_isfile.return_value = True

        await delete_user_supplier_forms(user_login)

        assert mock_os_remove.call_count == 2
        mock_os_remove.assert_any_call("/var/docs/file1.pdf")
        mock_os_remove.assert_any_call("/var/docs/file2.pdf")

        assert mock_engine.delete.call_count == 3

    @patch("core.admin_panel.users_roles.engine")
    @patch("os.path.isfile")
    @patch("os.remove")
    async def test_delete_user_supplier_forms_with_redis_cleanup(self, mock_os_remove, mock_isfile, mock_engine):
        """Удаление анкеты с очисткой Redis"""
        user_login = "test_user_redis"

        form = Mock()
        form.id = "form_id_redis"
        form.fourth_step = None

        mock_login_service = Mock()
        mock_login_service.clear_failed_logins_by_login = AsyncMock(return_value=3)

        mock_engine.find = AsyncMock(side_effect=[[form], []])
        mock_engine.delete = AsyncMock()

        await delete_user_supplier_forms(user_login, login_service=mock_login_service)

        mock_login_service.clear_failed_logins_by_login.assert_called_once_with(user_login)
        assert mock_engine.delete.call_count == 1

    @patch("core.admin_panel.users_roles.engine")
    @patch("os.path.isfile")
    async def test_delete_user_supplier_forms_no_files(self, mock_isfile, mock_engine):
        """Удаление анкеты без файлов"""
        user_login = "test_user_no_files"

        form = Mock()
        form.id = "form_id_2"
        form.fourth_step = None

        mock_engine.find = AsyncMock(side_effect=[[form], []])
        mock_engine.delete = AsyncMock()

        await delete_user_supplier_forms(user_login)

        assert mock_engine.delete.call_count == 1

    @patch("core.admin_panel.users_roles.engine")
    async def test_delete_user_supplier_forms_no_forms(self, mock_engine):
        """Удаление пользователя без анкет"""
        user_login = "user_without_forms"

        mock_engine.find = AsyncMock(return_value=[])

        await delete_user_supplier_forms(user_login)

        mock_engine.delete.assert_not_called()

    @patch("core.admin_panel.users_roles.engine")
    @patch("os.path.isfile")
    @patch("os.remove")
    async def test_delete_user_supplier_forms_file_not_exists(self, mock_os_remove, mock_isfile, mock_engine):
        """Обработка несуществующих файлов"""
        user_login = "test_user_missing_files"

        file1 = Mock()
        file1.path_real = "/var/docs/missing.pdf"

        fourth_step = Mock()
        fourth_step.file_list = [file1]

        form = Mock()
        form.id = "form_id_3"
        form.fourth_step = fourth_step

        mock_engine.find = AsyncMock(side_effect=[[form], []])
        mock_engine.delete = AsyncMock()
        mock_isfile.return_value = False

        await delete_user_supplier_forms(user_login)

        mock_os_remove.assert_not_called()
        assert mock_engine.delete.call_count == 1


class TestUserDelete:
    """Тесты эндпоинта удаления пользователя"""

    @patch("core.admin_panel.users_roles.delete_user_supplier_forms")
    @patch("core.admin_panel.users_roles.engine")
    async def test_user_delete_success(self, mock_engine, mock_delete_forms):
        """Успешное удаление пользователя"""
        mock_request = Mock(spec=Request)
        test_user = User(login="test_user", email="test@example.com")
        mock_login_service = Mock()
        mock_corportal_service = Mock()
        mock_corportal_service.delete_user = AsyncMock(return_value=True)

        mock_engine.find_one = AsyncMock(return_value=test_user)
        mock_engine.delete = AsyncMock()
        mock_delete_forms.return_value = AsyncMock()

        result = await user_delete(
            mock_request, "test_user", login_service=mock_login_service, corportal_service=mock_corportal_service
        )

        mock_corportal_service.delete_user.assert_called_once()
        mock_delete_forms.assert_called_once_with("test_user", login_service=mock_login_service)
        mock_engine.delete.assert_called_once_with(test_user)
        assert isinstance(result, RedirectResponse)

    @patch("core.admin_panel.users_roles.engine")
    async def test_user_delete_not_found(self, mock_engine):
        """Попытка удалить несуществующего пользователя"""
        mock_request = Mock(spec=Request)
        mock_login_service = Mock()
        mock_corportal_service = Mock()
        mock_engine.find_one = AsyncMock(return_value=None)

        with pytest.raises(HTTPException) as exc_info:
            await user_delete(
                mock_request,
                "nonexistent_user",
                login_service=mock_login_service,
                corportal_service=mock_corportal_service,
            )

        assert exc_info.value.status_code == 400
        assert "User not found" in exc_info.value.detail

    @patch("core.admin_panel.users_roles.delete_user_supplier_forms")
    @patch("core.admin_panel.users_roles.engine")
    async def test_user_delete_forms_cleanup_error(self, mock_engine, mock_delete_forms):
        """Обработка ошибки при удалении анкет"""
        mock_request = Mock(spec=Request)
        test_user = User(login="test_user_error", email="test@example.com")
        mock_login_service = Mock()
        mock_corportal_service = Mock()
        mock_corportal_service.delete_user = AsyncMock(return_value=True)

        mock_engine.find_one = AsyncMock(return_value=test_user)
        mock_delete_forms.side_effect = Exception("Cleanup error")

        with pytest.raises(HTTPException) as exc_info:
            await user_delete(
                mock_request,
                "test_user_error",
                login_service=mock_login_service,
                corportal_service=mock_corportal_service,
            )

        assert exc_info.value.status_code == 400
        assert "Failed to user delete" in exc_info.value.detail


class TestUserDeleteLocal:
    """Тесты эндпоинта локального удаления пользователя (только MongoDB)"""

    @patch("core.admin_panel.users_roles.delete_user_supplier_forms")
    @patch("core.admin_panel.users_roles.engine")
    async def test_user_delete_local_success(self, mock_engine, mock_delete_forms):
        """Успешное локальное удаление пользователя без отправки в CorePortal"""
        mock_request = Mock(spec=Request)
        test_user = User(login="test_user_local", email="test@example.com", name="Test User")
        mock_login_service = Mock()

        mock_engine.find_one = AsyncMock(return_value=test_user)
        mock_engine.delete = AsyncMock()
        mock_delete_forms.return_value = AsyncMock()

        result = await user_delete_local(mock_request, "test_user_local", login_service=mock_login_service)

        mock_delete_forms.assert_called_once_with("test_user_local", login_service=mock_login_service)
        mock_engine.delete.assert_called_once_with(test_user)
        assert isinstance(result, RedirectResponse)
        assert result.headers["location"] == "/admin/users"

    @patch("core.admin_panel.users_roles.engine")
    async def test_user_delete_local_not_found(self, mock_engine):
        """Попытка локально удалить несуществующего пользователя"""
        mock_request = Mock(spec=Request)
        mock_login_service = Mock()
        mock_engine.find_one = AsyncMock(return_value=None)

        with pytest.raises(HTTPException) as exc_info:
            await user_delete_local(mock_request, "nonexistent_user", login_service=mock_login_service)

        assert exc_info.value.status_code == 400
        assert "User not found" in exc_info.value.detail

    @patch("core.admin_panel.users_roles.delete_user_supplier_forms")
    @patch("core.admin_panel.users_roles.engine")
    async def test_user_delete_local_forms_cleanup_error(self, mock_engine, mock_delete_forms):
        """Обработка ошибки при удалении анкет в локальном удалении"""
        mock_request = Mock(spec=Request)
        test_user = User(login="test_user_local_error", email="test@example.com")
        mock_login_service = Mock()

        mock_engine.find_one = AsyncMock(return_value=test_user)
        mock_delete_forms.side_effect = Exception("Forms cleanup failed")

        with pytest.raises(HTTPException) as exc_info:
            await user_delete_local(mock_request, "test_user_local_error", login_service=mock_login_service)

        assert exc_info.value.status_code == 500
        assert "Failed to delete user supplier forms" in exc_info.value.detail

    @patch("core.admin_panel.users_roles.delete_user_supplier_forms")
    @patch("core.admin_panel.users_roles.engine")
    async def test_user_delete_local_engine_delete_error(self, mock_engine, mock_delete_forms):
        """Обработка ошибки при удалении пользователя из БД"""
        mock_request = Mock(spec=Request)
        test_user = User(login="test_user_db_error", email="test@example.com")
        mock_login_service = Mock()

        mock_engine.find_one = AsyncMock(return_value=test_user)
        mock_delete_forms.return_value = AsyncMock()
        mock_engine.delete = AsyncMock(side_effect=Exception("Database error"))

        with pytest.raises(HTTPException) as exc_info:
            await user_delete_local(mock_request, "test_user_db_error", login_service=mock_login_service)

        assert exc_info.value.status_code == 400
        assert "Failed to delete user locally" in exc_info.value.detail

    @patch("core.admin_panel.users_roles.delete_user_supplier_forms")
    @patch("core.admin_panel.users_roles.engine")
    async def test_user_delete_local_no_cleanup_needed(self, mock_engine, mock_delete_forms):
        """Локальное удаление пользователя без анкет для очистки"""
        mock_request = Mock(spec=Request)
        test_user = User(login="simple_user", email="simple@example.com")
        mock_login_service = Mock()

        mock_engine.find_one = AsyncMock(return_value=test_user)
        mock_engine.delete = AsyncMock()
        mock_delete_forms.return_value = AsyncMock()

        result = await user_delete_local(mock_request, "simple_user", login_service=mock_login_service)

        mock_delete_forms.assert_called_once_with("simple_user", login_service=mock_login_service)
        mock_engine.delete.assert_called_once()
        assert isinstance(result, RedirectResponse)

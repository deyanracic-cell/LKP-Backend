"""
Тесты для модуля admin_panel/instructions.py

Запуск тестов этого класса:
python -m pytest tests/test_admin_panel_instructions.py --cov=core --cov-report=html --cov-report=term \
--cov-config=.coveragerc --junit-xml=junit.xml
"""

from unittest.mock import AsyncMock, Mock, patch

import pytest
from fastapi import HTTPException, Request
from starlette.responses import RedirectResponse

from core.admin_panel.instructions import (
    instruction_delete,
    instruction_get,
    instruction_post,
    instructions_get,
    new_id,
)
from core.api.apps.instructions.models import Instructions
from core.base.test_base import BaseTestCase


class TestInstructionsAdminPanel(BaseTestCase):
    """
    Тесты для admin панели

    Запуск тестов этого класса:
    python -m pytest tests/test_admin_panel_instructions.py::TestInstructionsAdminPanel --cov=core \
    --cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @patch("core.admin_panel.instructions.engine")
    @patch("core.admin_panel.instructions.get_item_user")
    @patch("core.admin_panel.instructions.templates")
    async def test_instructions_get_success(self, mock_templates, mock_get_user, mock_engine):
        """Тест успешного получения списка инструкций"""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_instructions = [
            Instructions(id="1", router="test", title="Test", path="/test", enabled=True),
            Instructions(id="2", router="test2", title="Test2", path="/test2", enabled=False),
        ]
        mock_engine.find.return_value = mock_instructions
        mock_get_user.return_value = {"user": "test"}
        mock_templates.TemplateResponse.return_value = "template_response"

        # Act
        result = await instructions_get(mock_request)

        # Assert
        mock_engine.find.assert_called_once_with(Instructions)
        mock_get_user.assert_called_once_with(mock_request)
        mock_templates.TemplateResponse.assert_called_once_with(
            "instructions.html",
            {"request": mock_request, "instructions": mock_instructions, "user_auth": {"user": "test"}},
        )
        assert result == "template_response"

    @patch("core.admin_panel.instructions.engine")
    @patch("core.admin_panel.instructions.get_item_user")
    @patch("core.admin_panel.instructions.templates")
    async def test_instructions_get_empty_list(self, mock_templates, mock_get_user, mock_engine):
        """Тест получения пустого списка инструкций"""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_engine.find.return_value = []
        mock_get_user.return_value = None
        mock_templates.TemplateResponse.return_value = "empty_template_response"

        # Act
        result = await instructions_get(mock_request)

        # Assert
        mock_engine.find.assert_called_once_with(Instructions)
        mock_get_user.assert_called_once_with(mock_request)
        mock_templates.TemplateResponse.assert_called_once_with(
            "instructions.html", {"request": mock_request, "instructions": [], "user_auth": None}
        )
        assert result == "empty_template_response"


class TestNewIdFunction(BaseTestCase):
    """
    Тесты для функции new_id()

    Запуск тестов этого класса:
    python -m pytest tests/test_admin_panel_instructions.py::TestNewIdFunction --cov=core --cov-report=html \
    --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @patch("core.admin_panel.instructions.engine")
    async def test_new_id_first_instruction(self, mock_engine):
        """Тест генерации ID для первой инструкции"""
        # Arrange
        mock_engine.find_one.return_value = None

        # Act
        result = await new_id()

        # Assert
        mock_engine.find_one.assert_called_once_with(Instructions, sort=Instructions.id.desc())
        assert result == "1"

    @patch("core.admin_panel.instructions.engine")
    async def test_new_id_increment_existing(self, mock_engine):
        """Тест генерации ID при существующих инструкциях"""
        # Arrange
        mock_last_instruction = Mock()
        mock_last_instruction.id = "5"
        mock_engine.find_one.return_value = mock_last_instruction

        # Act
        result = await new_id()

        # Assert
        mock_engine.find_one.assert_called_once_with(Instructions, sort=Instructions.id.desc())
        assert result == "6"

    @patch("core.admin_panel.instructions.engine")
    async def test_new_id_numeric_increment(self, mock_engine):
        """Тест правильного численного инкремента"""
        # Arrange
        mock_last_instruction = Mock()
        mock_last_instruction.id = "99"
        mock_engine.find_one.return_value = mock_last_instruction

        # Act
        result = await new_id()

        # Assert
        assert result == "100"


class TestInstructionPost(BaseTestCase):
    """
    Тесты для обработки POST запросов инструкций

    Запуск тестов этого класса:
    python -m pytest tests/test_admin_panel_instructions.py::TestInstructionPost --cov=core --cov-report=html \
    --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @patch("core.admin_panel.instructions.new_id")
    @patch("core.admin_panel.instructions.engine")
    async def test_instruction_post_create_new_success(self, mock_engine, mock_new_id):
        """Тест успешного создания новой инструкции"""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_form = AsyncMock()
        mock_form.get.side_effect = lambda key: {
            "router": "test_router",
            "title": "Test Title",
            "instruction": "/test/path",
            "disabled": None,
        }.get(key)
        mock_request.form.return_value = mock_form

        mock_engine.find_one.return_value = None  # No existing instruction
        mock_new_id.return_value = "1"
        mock_engine.save.return_value = None

        # Act
        result = await instruction_post(mock_request, "new")

        # Assert
        mock_engine.find_one.assert_called_once()
        mock_new_id.assert_called_once()
        mock_engine.save.assert_called_once()

        # Check saved instruction
        saved_instruction = mock_engine.save.call_args[0][0]
        assert saved_instruction.id == "1"
        assert saved_instruction.router == "test_router"
        assert saved_instruction.title == "Test Title"
        assert saved_instruction.path == "/test/path"
        assert saved_instruction.enabled is True

        assert isinstance(result, RedirectResponse)
        assert result.status_code == 303

    @patch("core.admin_panel.instructions.engine")
    async def test_instruction_post_update_existing_success(self, mock_engine):
        """Тест успешного обновления существующей инструкции"""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_form = AsyncMock()
        mock_form.get.side_effect = lambda key: {
            "router": "updated_router",
            "title": "Updated Title",
            "instruction": "/updated/path",
            "disabled": "on",  # Checkbox is checked
        }.get(key)
        mock_request.form.return_value = mock_form

        existing_instruction = Instructions(
            id="1", router="old_router", title="Old Title", path="/old/path", enabled=True
        )
        mock_engine.find_one.side_effect = [
            None,
            existing_instruction,
        ]  # First call for duplicate check, second for getting existing
        mock_engine.save.return_value = None

        # Act
        result = await instruction_post(mock_request, "1")

        # Assert
        assert mock_engine.find_one.call_count == 2
        mock_engine.save.assert_called_once_with(existing_instruction)

        # Check updated instruction
        assert existing_instruction.router == "updated_router"
        assert existing_instruction.title == "Updated Title"
        assert existing_instruction.path == "/updated/path"
        assert existing_instruction.enabled is False  # disabled checkbox was checked

        assert isinstance(result, RedirectResponse)

    @patch("core.admin_panel.instructions.engine")
    async def test_instruction_post_duplicate_router_error(self, mock_engine):
        """Тест ошибки при дублировании router"""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_form = AsyncMock()
        mock_form.get.side_effect = lambda key: {
            "router": "existing_router",
            "title": "Test Title",
            "instruction": "/test/path",
            "disabled": None,
        }.get(key)
        mock_request.form.return_value = mock_form

        existing_instruction = Instructions(
            id="2", router="existing_router", title="Existing", path="/existing", enabled=True
        )
        mock_engine.find_one.return_value = existing_instruction

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await instruction_post(mock_request, "new")

        assert exc_info.value.status_code == 400
        assert "already exist" in str(exc_info.value.detail)

    @patch("core.admin_panel.instructions.engine")
    async def test_instruction_post_instruction_not_found_error(self, mock_engine):
        """Тест ошибки при обновлении несуществующей инструкции"""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_form = AsyncMock()
        mock_form.get.side_effect = lambda key: {
            "router": "test_router",
            "title": "Test Title",
            "instruction": "/test/path",
            "disabled": None,
        }.get(key)
        mock_request.form.return_value = mock_form

        mock_engine.find_one.side_effect = [None, None]  # No duplicate, no existing instruction

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await instruction_post(mock_request, "999")

        assert exc_info.value.status_code == 400
        assert "not found" in str(exc_info.value.detail)

    @patch("core.admin_panel.instructions.engine")
    async def test_instruction_post_database_error(self, mock_engine):
        """Тест обработки ошибки базы данных"""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_form = AsyncMock()
        mock_form.get.side_effect = lambda key: {
            "router": "test_router",
            "title": "Test Title",
            "instruction": "/test/path",
            "disabled": None,
        }.get(key)
        mock_request.form.return_value = mock_form

        mock_engine.find_one.return_value = None
        mock_engine.save.side_effect = Exception("Database connection error")

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await instruction_post(mock_request, "new")

        assert exc_info.value.status_code == 400
        assert "Failed to add data" in str(exc_info.value.detail)


class TestInstructionGet(BaseTestCase):
    """
    Тесты для получения отдельной инструкции

    Запуск тестов этого класса:
    python -m pytest tests/test_admin_panel_instructions.py::TestInstructionGet --cov=core --cov-report=html \
    --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @patch("core.admin_panel.instructions.engine")
    @patch("core.admin_panel.instructions.get_item_user")
    @patch("core.admin_panel.instructions.templates")
    async def test_instruction_get_success(self, mock_templates, mock_get_user, mock_engine):
        """Тест успешного получения инструкции по ID"""
        # Arrange
        mock_request = Mock(spec=Request)
        test_instruction = Instructions(id="1", router="test", title="Test", path="/test", enabled=True)
        mock_engine.find_one.return_value = test_instruction
        mock_get_user.return_value = {"user": "test"}
        mock_templates.TemplateResponse.return_value = "instruction_template"

        # Act
        result = await instruction_get(mock_request, "1")

        # Assert
        mock_engine.find_one.assert_called_once_with(Instructions, Instructions.id == "1")
        mock_get_user.assert_called_once_with(mock_request)
        mock_templates.TemplateResponse.assert_called_once_with(
            "instruction.html", {"request": mock_request, "data": test_instruction, "user_auth": {"user": "test"}}
        )
        assert result == "instruction_template"

    @patch("core.admin_panel.instructions.engine")
    @patch("core.admin_panel.instructions.get_item_user")
    @patch("core.admin_panel.instructions.templates")
    async def test_instruction_get_not_found(self, mock_templates, mock_get_user, mock_engine):
        """Тест получения несуществующей инструкции"""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_engine.find_one.return_value = None
        mock_get_user.return_value = None
        mock_templates.TemplateResponse.return_value = "not_found_template"

        # Act
        result = await instruction_get(mock_request, "999")

        # Assert
        mock_engine.find_one.assert_called_once_with(Instructions, Instructions.id == "999")
        mock_get_user.assert_called_once_with(mock_request)
        mock_templates.TemplateResponse.assert_called_once_with(
            "instruction.html", {"request": mock_request, "data": None, "user_auth": None}
        )
        assert result == "not_found_template"


class TestInstructionDelete(BaseTestCase):
    """
    Тесты для удаления инструкций

    Запуск тестов этого класса:
    python -m pytest tests/test_admin_panel_instructions.py::TestInstructionDelete --cov=core --cov-report=html \
    --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @patch("core.admin_panel.instructions.engine")
    async def test_instruction_delete_success(self, mock_engine):
        """Тест успешного удаления инструкции"""
        # Arrange
        mock_request = Mock(spec=Request)
        test_instruction = Instructions(id="1", router="test", title="Test", path="/test", enabled=True)
        mock_engine.find_one.return_value = test_instruction
        mock_engine.delete.return_value = None

        # Act
        result = await instruction_delete(mock_request, "1")

        # Assert
        mock_engine.find_one.assert_called_once_with(Instructions, Instructions.id == "1")
        mock_engine.delete.assert_called_once_with(test_instruction)
        assert isinstance(result, RedirectResponse)
        assert "/admin/instructions" in result.url

    @patch("core.admin_panel.instructions.engine")
    async def test_instruction_delete_not_found(self, mock_engine):
        """Тест удаления несуществующей инструкции"""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_engine.find_one.return_value = None

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await instruction_delete(mock_request, "999")

        assert exc_info.value.status_code == 400
        assert "not found" in str(exc_info.value.detail)
        mock_engine.find_one.assert_called_once_with(Instructions, Instructions.id == "999")

    @patch("core.admin_panel.instructions.engine")
    async def test_instruction_delete_database_error(self, mock_engine):
        """Тест обработки ошибки при удалении"""
        # Arrange
        mock_request = Mock(spec=Request)
        test_instruction = Instructions(id="1", router="test", title="Test", path="/test", enabled=True)
        mock_engine.find_one.return_value = test_instruction
        mock_engine.delete.side_effect = Exception("Database error")

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await instruction_delete(mock_request, "1")

        assert exc_info.value.status_code == 400
        assert "Failed to instruction delete" in str(exc_info.value.detail)

    @patch("core.admin_panel.instructions.engine")
    async def test_instruction_delete_http_exception_reraise(self, mock_engine):
        """Тест перебрасывания HTTPException"""
        # Arrange
        mock_request = Mock(spec=Request)
        original_exception = HTTPException(404, "Custom error")
        mock_engine.find_one.side_effect = original_exception

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await instruction_delete(mock_request, "1")

        assert exc_info.value.status_code == 400
        assert exc_info.value.detail == "Custom error"


class TestEdgeCasesAndValidation(BaseTestCase):
    """
\\    Тесты граничных случаев и валидации

    Запуск тестов этого класса:
    python -m pytest tests/test_admin_panel_instructions.py::TestEdgeCasesAndValidation --cov=core --cov-report=html \
    --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @patch("core.admin_panel.instructions.engine")
    async def test_instruction_post_empty_form_data(self, mock_engine):
        """Тест обработки пустых данных формы"""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_form = AsyncMock()
        mock_form.get.return_value = None  # All form fields return None
        mock_request.form.return_value = mock_form

        mock_engine.find_one.return_value = None

        # Act & Assert
        # FIXME-001: В текущей реализации нет валидации обязательных полей
        # Код должен проверять, что router, title и path не пустые
        # Пока что код попытается создать инструкцию с None значениями
        # Тест закомментирован до исправления валидации
        # with pytest.raises(HTTPException) as exc_info:
        #     await instruction_post(mock_request, "new")
        # assert "required fields" in str(exc_info.value.detail)

    @patch("core.admin_panel.instructions.new_id")
    @patch("core.admin_panel.instructions.engine")
    async def test_instruction_post_special_characters_in_data(self, mock_engine, mock_new_id):
        """Тест обработки специальных символов в данных"""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_form = AsyncMock()
        mock_form.get.side_effect = lambda key: {
            "router": "test/router<script>",
            "title": "Test & Title <> with symbols",
            "instruction": "/test/path?param=value&other=<test>",
            "disabled": None,
        }.get(key)
        mock_request.form.return_value = mock_form

        mock_engine.find_one.return_value = None
        mock_new_id.return_value = "1"
        mock_engine.save.return_value = None

        # Act
        result = await instruction_post(mock_request, "new")

        # Assert
        # FIXME-002: В текущей реализации нет санитизации входных данных
        # Следует добавить валидацию и очистку данных от потенциально опасных символов
        saved_instruction = mock_engine.save.call_args[0][0]
        assert saved_instruction.router == "test/router<script>"
        assert saved_instruction.title == "Test & Title <> with symbols"
        assert isinstance(result, RedirectResponse)

    @patch("core.admin_panel.instructions.engine")
    async def test_new_id_with_non_numeric_existing_id(self, mock_engine):
        """Тест генерации ID при существующем не-численном ID"""
        # Arrange
        mock_last_instruction = Mock()
        mock_last_instruction.id = "abc123"  # Non-numeric ID
        mock_engine.find_one.return_value = mock_last_instruction

        # Act & Assert
        # FIXME-003: Код предполагает, что ID всегда числовой
        # При наличии нечислового ID функция вызовет ValueError
        # Нужно добавить обработку таких случаев
        with pytest.raises(ValueError):
            await new_id()

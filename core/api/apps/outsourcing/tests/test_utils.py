"""
Модульные тесты для модуля утилит аутсорсинга.
"""

import json
from unittest.mock import Mock

import pytest

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.exceptions import OutsourcingException
from core.api.apps.outsourcing.utils import add_parameter, add_user_body, validate


class TestOutsourcingUtils:
    """Тестовый класс для утилитарных функций аутсорсинга."""

    def test_add_parameter_with_valid_string(self) -> None:
        """Тест add_parameter с корректным строковым значением."""
        params = {"existing": "value"}
        name = "new_param"
        value = "test_value"

        result = add_parameter(name, value, params)

        assert result[name] == value
        assert result["existing"] == "value"
        assert len(result) == 2

    def test_add_parameter_with_valid_int(self) -> None:
        """Тест add_parameter с корректным целочисленным значением."""
        params = {}
        name = "count"
        value = 42

        result = add_parameter(name, value, params)

        assert result[name] == value
        assert len(result) == 1

    def test_add_parameter_with_zero_int(self) -> None:
        """Тест add_parameter с нулевым целочисленным значением."""
        params = {}
        name = "count"
        value = 0

        result = add_parameter(name, value, params)

        assert result[name] == value
        assert len(result) == 1

    def test_add_parameter_with_empty_string(self) -> None:
        """Тест add_parameter с пустым строковым значением."""
        params = {"existing": "value"}
        name = "empty_param"
        value = ""

        result = add_parameter(name, value, params)

        assert name not in result
        assert result["existing"] == "value"
        assert len(result) == 1

    def test_add_parameter_with_none_value(self) -> None:
        """Тест add_parameter со значением None."""
        params = {"existing": "value"}
        name = "none_param"
        value = None

        result = add_parameter(name, value, params)

        assert name not in result
        assert result["existing"] == "value"
        assert len(result) == 1

    def test_add_parameter_with_none_string(self) -> None:
        """Тест add_parameter со строковым значением 'None'."""
        params = {}
        name = "param"
        value = "None"

        result = add_parameter(name, value, params)

        assert name not in result
        assert len(result) == 0

    def test_add_parameter_with_undefined_string(self) -> None:
        """Тест add_parameter со строковым значением 'undefined'."""
        params = {}
        name = "param"
        value = "undefined"

        result = add_parameter(name, value, params)

        assert name not in result
        assert len(result) == 0

    def test_add_parameter_with_false_boolean(self) -> None:
        """Тест add_parameter с булевым значением False."""
        params = {}
        name = "param"
        value = False

        result = add_parameter(name, value, params)

        assert result[name] == value
        assert len(result) == 1

    def test_add_parameter_with_true_boolean(self) -> None:
        """Тест add_parameter с булевым значением True."""
        params = {}
        name = "param"
        value = True

        result = add_parameter(name, value, params)

        assert result[name] == value
        assert len(result) == 1

    def test_add_user_body_success(self, test_user: User) -> None:
        """Тест успешного добавления данных пользователя в body."""
        from core.api.apps.outsourcing.schemas.body import OutsourcingApplicationCompleteBody

        body = OutsourcingApplicationCompleteBody(
            dateFrom="2023-12-01",
            store="store-1",
            userLogin="test@supplier.com",
            dateTo="2023-12-31",
        )

        result = add_user_body(body, test_user)

        assert "user_uuid" in result
        assert "user_login" in result
        assert result["user_uuid"] == test_user.UUID
        assert result["user_login"] == test_user.login
        assert result["date_from"] == "2023-12-01"
        assert result["store"] == "store-1"

    def test_add_user_body_preserves_original_data(self, test_user: User) -> None:
        """Тест, что add_user_body сохраняет все исходные данные body."""
        from core.api.apps.outsourcing.schemas.body import (
            OutsourcingApplicationAddRow,
            OutsourcingApplicationAddRowBody,
        )

        body = OutsourcingApplicationAddRowBody(
            typeWork="work-type-1",
            direction="direction-1",
            store="store-1",
            guidStringTask="guid-string-task-1",
            employees=[
                OutsourcingApplicationAddRow(
                    employee="employee-guid-1",
                    dateFrom="2023-12-01",
                    dateTo="2023-12-01",
                    guidStringTask="guid-string-task-1",
                    deleted=False,
                )
            ],
        )

        result = add_user_body(body, test_user)

        assert result["type_work"] == "work-type-1"
        assert result["direction"] == "direction-1"
        assert result["store"] == "store-1"
        assert result["guid_string_task"] == "guid-string-task-1"
        assert len(result["employees"]) == 1
        assert result["user_uuid"] == test_user.UUID
        assert result["user_login"] == test_user.login

    def test_validate_with_valid_dict(self) -> None:
        """Тест функции validate с корректным словарем."""
        content = {"data": "test", "status": "success"}

        # Выполнение и проверка - не должно выбрасывать исключение
        validate(content)

    def test_validate_with_valid_list(self) -> None:
        """Тест функции validate с корректным списком."""
        content = [{"item": "test"}]

        # не должно выбрасывать исключение
        validate(content)

    def test_validate_with_empty_content(self) -> None:
        """Тест функции validate с пустым содержимым."""
        content = None

        with pytest.raises(Exception) as exc_info:
            validate(content)

        assert "при получении данных произошла ошибка" in str(exc_info.value)

    def test_validate_with_empty_dict(self) -> None:
        """Тест функции validate с пустым словарем."""
        content = {}

        # должно выбрасывать исключение для пустого содержимого
        with pytest.raises(Exception) as exc_info:
            validate(content)

        assert "при получении данных произошла ошибка" in str(exc_info.value)

    def test_validate_with_error_dict(self) -> None:
        """Тест функции validate с ошибкой в словаре."""
        content = {"error": True, "messages": ["Test error message", "Another error"]}

        with pytest.raises(OutsourcingException) as exc_info:
            validate(content)

        assert "Test error message" in str(exc_info.value)
        assert "Another error" in str(exc_info.value)

    def test_validate_with_error_dict_no_messages(self) -> None:
        """Тест функции validate с ошибкой в словаре, но без сообщений."""
        content = {"error": True}

        with pytest.raises((OutsourcingException, TypeError)):
            validate(content)

    def test_validate_with_false_error_flag(self) -> None:
        """Тест функции validate с флагом ошибки, установленным в False."""
        content = {"error": False, "data": "test"}

        # не должно выбрасывать исключение
        validate(content)

    # FIXME-004: Функция validate имеет непоследовательную обработку ошибок для объектов с status_code
    # Она проверяет status_code == 400, но не обрабатывает другие HTTP-коды состояния правильно
    def test_validate_with_status_code_400(self) -> None:
        """Тест функции validate с объектом, имеющим status_code 400."""
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.body = json.dumps({"messages": ["Bad request error"]})

        with pytest.raises(OutsourcingException) as exc_info:
            validate(mock_response)

        assert "Bad request error" in str(exc_info.value)

    def test_validate_with_status_code_200(self) -> None:
        """Тест функции validate с объектом, имеющим status_code 200."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.body = json.dumps({"data": "success"})

        # не должно выбрасывать исключение для статуса, отличного от 400
        validate(mock_response)

    def test_validate_with_status_code_500(self) -> None:
        """Тест функции validate с объектом, имеющим status_code 500."""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.body = json.dumps({"messages": ["Server error"]})

        # в настоящее время не обрабатывает ошибки 500, не должно выбрасывать
        validate(mock_response)

    def test_validate_with_invalid_json_body(self) -> None:
        """Тест функции validate с некорректным JSON в body."""
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.body = "invalid json"

        # должно выбрасывать из-за ошибки парсинга JSON
        with pytest.raises(json.JSONDecodeError):
            validate(mock_response)

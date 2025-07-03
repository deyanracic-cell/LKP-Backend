"""
Unit tests for outsourcing utils module.
"""

import json
from unittest.mock import Mock

import pytest

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.exceptions import OutsourcingException
from core.api.apps.outsourcing.utils import add_parameter, add_user_body, validate


class TestOutsourcingUtils:
    """Test class for outsourcing utility functions."""

    def test_add_parameter_with_valid_string(self) -> None:
        """Test add_parameter with valid string value."""
        # Arrange
        params = {"existing": "value"}
        name = "new_param"
        value = "test_value"

        # Act
        result = add_parameter(name, value, params)

        # Assert
        assert result[name] == value
        assert result["existing"] == "value"
        assert len(result) == 2

    def test_add_parameter_with_valid_int(self) -> None:
        """Test add_parameter with valid integer value."""
        # Arrange
        params = {}
        name = "count"
        value = 42

        # Act
        result = add_parameter(name, value, params)

        # Assert
        assert result[name] == value
        assert len(result) == 1

    def test_add_parameter_with_zero_int(self) -> None:
        """Test add_parameter with zero integer value."""
        # Arrange
        params = {}
        name = "count"
        value = 0

        # Act
        result = add_parameter(name, value, params)

        # Assert
        assert result[name] == value
        assert len(result) == 1

    def test_add_parameter_with_empty_string(self) -> None:
        """Test add_parameter with empty string value."""
        # Arrange
        params = {"existing": "value"}
        name = "empty_param"
        value = ""

        # Act
        result = add_parameter(name, value, params)

        # Assert
        assert name not in result
        assert result["existing"] == "value"
        assert len(result) == 1

    def test_add_parameter_with_none_value(self) -> None:
        """Test add_parameter with None value."""
        # Arrange
        params = {"existing": "value"}
        name = "none_param"
        value = None

        # Act
        result = add_parameter(name, value, params)

        # Assert
        assert name not in result
        assert result["existing"] == "value"
        assert len(result) == 1

    def test_add_parameter_with_none_string(self) -> None:
        """Test add_parameter with 'None' string value."""
        # Arrange
        params = {}
        name = "param"
        value = "None"

        # Act
        result = add_parameter(name, value, params)

        # Assert
        assert name not in result
        assert len(result) == 0

    def test_add_parameter_with_undefined_string(self) -> None:
        """Test add_parameter with 'undefined' string value."""
        # Arrange
        params = {}
        name = "param"
        value = "undefined"

        # Act
        result = add_parameter(name, value, params)

        # Assert
        assert name not in result
        assert len(result) == 0

    def test_add_parameter_with_false_boolean(self) -> None:
        """Test add_parameter with False boolean value."""
        # Arrange
        params = {}
        name = "param"
        value = False

        # Act
        result = add_parameter(name, value, params)

        # Assert
        assert result[name] == value
        assert len(result) == 1

    def test_add_parameter_with_true_boolean(self) -> None:
        """Test add_parameter with True boolean value."""
        # Arrange
        params = {}
        name = "param"
        value = True

        # Act
        result = add_parameter(name, value, params)

        # Assert
        assert result[name] == value
        assert len(result) == 1

    def test_add_user_body_success(self, test_user: User) -> None:
        """Test successful addition of user data to body."""
        # Arrange
        from core.api.apps.outsourcing.schemas.body import OutsourcingApplicationCompleteBody

        body = OutsourcingApplicationCompleteBody(
            dateFrom="2023-12-01",
            store="store-1",
            userLogin="test@supplier.com",
            dateTo="2023-12-31",
        )

        # Act
        result = add_user_body(body, test_user)

        # Assert
        assert "user_uuid" in result
        assert "user_login" in result
        assert result["user_uuid"] == test_user.UUID
        assert result["user_login"] == test_user.login
        assert result["date_from"] == "2023-12-01"
        assert result["store"] == "store-1"

    def test_add_user_body_preserves_original_data(self, test_user: User) -> None:
        """Test that add_user_body preserves all original body data."""
        # Arrange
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

        # Act
        result = add_user_body(body, test_user)

        # Assert
        assert result["type_work"] == "work-type-1"
        assert result["direction"] == "direction-1"
        assert result["store"] == "store-1"
        assert result["guid_string_task"] == "guid-string-task-1"
        assert len(result["employees"]) == 1
        assert result["user_uuid"] == test_user.UUID
        assert result["user_login"] == test_user.login

    def test_validate_with_valid_dict(self) -> None:
        """Test validate function with valid dictionary."""
        # Arrange
        content = {"data": "test", "status": "success"}

        # Act & Assert - should not raise exception
        validate(content)

    def test_validate_with_valid_list(self) -> None:
        """Test validate function with valid list."""
        # Arrange
        content = [{"item": "test"}]

        # Act & Assert - should not raise exception
        validate(content)

    def test_validate_with_empty_content(self) -> None:
        """Test validate function with empty content."""
        # Arrange
        content = None

        # Act & Assert
        with pytest.raises(Exception) as exc_info:
            validate(content)

        assert "при получении данных произошла ошибка" in str(exc_info.value)

    def test_validate_with_empty_dict(self) -> None:
        """Test validate function with empty dictionary."""
        # Arrange
        content = {}

        # Act & Assert - should raise exception for empty content
        with pytest.raises(Exception) as exc_info:
            validate(content)

        assert "при получении данных произошла ошибка" in str(exc_info.value)

    def test_validate_with_error_dict(self) -> None:
        """Test validate function with error in dictionary."""
        # Arrange
        content = {"error": True, "messages": ["Test error message", "Another error"]}

        # Act & Assert
        with pytest.raises(OutsourcingException) as exc_info:
            validate(content)

        assert "Test error message" in str(exc_info.value)
        assert "Another error" in str(exc_info.value)

    def test_validate_with_error_dict_no_messages(self) -> None:
        """Test validate function with error dict but no messages."""
        # Arrange
        content = {"error": True}

        # Act & Assert
        with pytest.raises((OutsourcingException, TypeError)):
            validate(content)

    def test_validate_with_false_error_flag(self) -> None:
        """Test validate function with error flag set to False."""
        # Arrange
        content = {"error": False, "data": "test"}

        # Act & Assert - should not raise exception
        validate(content)

    # FIXME-004: The validate function has inconsistent error handling for objects with status_code
    # It checks for status_code == 400 but doesn't handle other HTTP status codes properly
    def test_validate_with_status_code_400(self) -> None:
        """Test validate function with object having status_code 400."""
        # Arrange
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.body = json.dumps({"messages": ["Bad request error"]})

        # Act & Assert
        with pytest.raises(OutsourcingException) as exc_info:
            validate(mock_response)

        assert "Bad request error" in str(exc_info.value)

    def test_validate_with_status_code_200(self) -> None:
        """Test validate function with object having status_code 200."""
        # Arrange
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.body = json.dumps({"data": "success"})

        # Act & Assert - should not raise exception for non-400 status
        validate(mock_response)

    def test_validate_with_status_code_500(self) -> None:
        """Test validate function with object having status_code 500."""
        # Arrange
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.body = json.dumps({"messages": ["Server error"]})

        # Act & Assert - currently doesn't handle 500 errors, should not raise
        validate(mock_response)

    def test_validate_with_invalid_json_body(self) -> None:
        """Test validate function with invalid JSON in body."""
        # Arrange
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.body = "invalid json"

        # Act & Assert - should raise due to JSON parsing error
        with pytest.raises(json.JSONDecodeError):
            validate(mock_response)

"""Тесты для исключений авторизации.

Запуск:
    python -m pytest tests/unit/core/api/apps/auth/test_exceptions.py -v
"""

import pytest

from core.api.apps.auth.exceptions import AuthException


class TestAuthExceptions:
    """Тесты для исключений авторизации."""

    def test_auth_exception(self):
        """Тест создания и обработки исключения AuthException."""
        # Arrange
        error_message = "Тестовая ошибка авторизации"

        # Act / Assert
        with pytest.raises(AuthException) as excinfo:
            raise AuthException(error_message)

        # Assert
        assert str(excinfo.value) == error_message

    def test_auth_exception_inheritance(self):
        """Тест наследования исключения AuthException."""
        # Arrange
        exception = AuthException("Тестовая ошибка")

        # Assert
        assert isinstance(exception, Exception)
        assert issubclass(AuthException, Exception)

"""Тесты для исключений авторизации.

Запуск:
    python -m pytest tests/unit/core/api/apps/auth/test_exceptions.py -v
"""

import pytest

from core.api.apps.auth.exceptions import (
    AuthException,
    CheckFormException,
    CheckSupplierException,
    FormSupplierException,
    PortalCheckException,
    RegistrationSupplierException,
    WaresGroupsException,
)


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


class TestPortalCheckExceptions:
    """Тесты для исключений проверки портала.

    Запуск тестов этого класса:
    python -m pytest core/api/apps/auth/tests/test_exceptions.py::TestPortalCheckExceptions --cov=core \
    --cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml -v
    """

    def test_portal_check_exception(self):
        """Тест создания и обработки исключения PortalCheckException."""
        # Arrange
        error_message = "Тестовая ошибка проверки портала"

        # Act / Assert
        with pytest.raises(PortalCheckException) as excinfo:
            raise PortalCheckException(error_message)

        # Assert
        assert str(excinfo.value) == error_message

    def test_portal_check_exception_inheritance(self):
        """Тест наследования исключения PortalCheckException от AuthException."""
        # Arrange
        exception = PortalCheckException("Тестовая ошибка")

        # Assert
        assert isinstance(exception, AuthException)
        assert isinstance(exception, Exception)
        assert issubclass(PortalCheckException, AuthException)
        assert issubclass(PortalCheckException, Exception)

    def test_wares_groups_exception(self):
        """Тест создания и обработки исключения WaresGroupsException."""
        # Arrange
        error_message = 'Портал Битрикс недоступен. Ошибка запроса "https://example.com/api/lkp/waresGroups.php"'

        # Act / Assert
        with pytest.raises(WaresGroupsException) as excinfo:
            raise WaresGroupsException(error_message)

        # Assert
        assert str(excinfo.value) == error_message

    def test_wares_groups_exception_inheritance(self):
        """Тест наследования исключения WaresGroupsException."""
        # Arrange
        exception = WaresGroupsException("Тестовая ошибка")

        # Assert
        assert isinstance(exception, PortalCheckException)
        assert isinstance(exception, AuthException)
        assert isinstance(exception, Exception)
        assert issubclass(WaresGroupsException, PortalCheckException)
        assert issubclass(WaresGroupsException, AuthException)

    def test_registration_supplier_exception(self):
        """Тест создания и обработки исключения RegistrationSupplierException."""
        # Arrange
        error_message = (
            'Портал Битрикс недоступен. Ошибка запроса "https://example.com/api/lkp/registrationSupplier.php"'
        )

        # Act / Assert
        with pytest.raises(RegistrationSupplierException) as excinfo:
            raise RegistrationSupplierException(error_message)

        # Assert
        assert str(excinfo.value) == error_message

    def test_registration_supplier_exception_inheritance(self):
        """Тест наследования исключения RegistrationSupplierException."""
        # Arrange
        exception = RegistrationSupplierException("Тестовая ошибка")

        # Assert
        assert isinstance(exception, PortalCheckException)
        assert isinstance(exception, AuthException)
        assert isinstance(exception, Exception)
        assert issubclass(RegistrationSupplierException, PortalCheckException)

    def test_form_supplier_exception(self):
        """Тест создания и обработки исключения FormSupplierException."""
        # Arrange
        error_message = 'Портал Битрикс недоступен. Ошибка запроса "https://example.com/api/lkp/formSupplier.php"'

        # Act / Assert
        with pytest.raises(FormSupplierException) as excinfo:
            raise FormSupplierException(error_message)

        # Assert
        assert str(excinfo.value) == error_message

    def test_form_supplier_exception_inheritance(self):
        """Тест наследования исключения FormSupplierException."""
        # Arrange
        exception = FormSupplierException("Тестовая ошибка")

        # Assert
        assert isinstance(exception, PortalCheckException)
        assert isinstance(exception, AuthException)
        assert isinstance(exception, Exception)
        assert issubclass(FormSupplierException, PortalCheckException)

    def test_check_supplier_exception(self):
        """Тест создания и обработки исключения CheckSupplierException."""
        # Arrange
        error_message = 'Портал Битрикс недоступен. Ошибка запроса "https://example.com/api/lkp/checkSupplier.php"'

        # Act / Assert
        with pytest.raises(CheckSupplierException) as excinfo:
            raise CheckSupplierException(error_message)

        # Assert
        assert str(excinfo.value) == error_message

    def test_check_supplier_exception_inheritance(self):
        """Тест наследования исключения CheckSupplierException."""
        # Arrange
        exception = CheckSupplierException("Тестовая ошибка")

        # Assert
        assert isinstance(exception, PortalCheckException)
        assert isinstance(exception, AuthException)
        assert isinstance(exception, Exception)
        assert issubclass(CheckSupplierException, PortalCheckException)

    def test_check_form_exception(self):
        """Тест создания и обработки исключения CheckFormException."""
        # Arrange
        error_message = 'Портал Битрикс недоступен. Ошибка запроса "https://example.com/api/lkp/checkForm.php"'

        # Act / Assert
        with pytest.raises(CheckFormException) as excinfo:
            raise CheckFormException(error_message)

        # Assert
        assert str(excinfo.value) == error_message

    def test_check_form_exception_inheritance(self):
        """Тест наследования исключения CheckFormException."""
        # Arrange
        exception = CheckFormException("Тестовая ошибка")

        # Assert
        assert isinstance(exception, PortalCheckException)
        assert isinstance(exception, AuthException)
        assert isinstance(exception, Exception)
        assert issubclass(CheckFormException, PortalCheckException)

    def test_all_portal_exceptions_are_catchable_by_portal_check_exception(self):
        """Тест что все Portal*Exception можно поймать через PortalCheckException."""
        # Arrange
        portal_exceptions = [
            WaresGroupsException("test"),
            RegistrationSupplierException("test"),
            FormSupplierException("test"),
            CheckSupplierException("test"),
            CheckFormException("test"),
        ]

        # Act / Assert
        for exception in portal_exceptions:
            with pytest.raises(PortalCheckException):
                raise exception

    def test_all_portal_exceptions_are_catchable_by_auth_exception(self):
        """Тест что все Portal*Exception можно поймать через AuthException."""
        # Arrange
        portal_exceptions = [
            PortalCheckException("test"),
            WaresGroupsException("test"),
            RegistrationSupplierException("test"),
            FormSupplierException("test"),
            CheckSupplierException("test"),
            CheckFormException("test"),
        ]

        # Act / Assert
        for exception in portal_exceptions:
            with pytest.raises(AuthException):
                raise exception

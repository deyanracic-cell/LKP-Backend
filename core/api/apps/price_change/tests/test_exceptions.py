"""Тесты для исключений price_change модуля.

Запуск тестов:
python -m pytest core/api/apps/price_change/tests/test_exceptions.py -v
"""

import pytest

from core.api.apps.price_change.exceptions import (
    ApplicationGetException,
    ApplicationSendException,
    ExternalServiceException,
    PriceChangeException,
    ValidationException,
)


class TestPriceChangeExceptions:
    """Тесты для исключений price_change."""

    def test_price_change_exception(self):
        """Тест базового исключения PriceChangeException."""
        message = "Тестовая ошибка"

        with pytest.raises(PriceChangeException) as exc_info:
            raise PriceChangeException(message)

        assert str(exc_info.value) == message
        assert isinstance(exc_info.value, Exception)

    def test_application_get_exception(self):
        """Тест исключения ApplicationGetException."""
        status_code = 404
        detail = "Заявка не найдена"

        with pytest.raises(ApplicationGetException) as exc_info:
            raise ApplicationGetException(status_code=status_code, detail=detail)

        exception = exc_info.value
        assert exception.status_code == status_code
        assert exception.detail == detail
        assert str(exception) == f"{status_code}: {detail}"

    def test_application_send_exception(self):
        """Тест исключения ApplicationSendException."""
        status_code = 500
        detail = "Ошибка отправки заявки"

        with pytest.raises(ApplicationSendException) as exc_info:
            raise ApplicationSendException(status_code=status_code, detail=detail)

        exception = exc_info.value
        assert exception.status_code == status_code
        assert exception.detail == detail
        assert str(exception) == f"{status_code}: {detail}"

    def test_validation_exception(self):
        """Тест исключения ValidationException."""
        message = "Ошибка валидации данных"

        with pytest.raises(ValidationException) as exc_info:
            raise ValidationException(message)

        assert str(exc_info.value) == message
        assert isinstance(exc_info.value, Exception)

    def test_external_service_exception(self):
        """Тест исключения ExternalServiceException."""
        message = "Сервер 1С недоступен"

        with pytest.raises(ExternalServiceException) as exc_info:
            raise ExternalServiceException(message)

        assert str(exc_info.value) == message
        assert isinstance(exc_info.value, Exception)

    def test_exceptions_inheritance(self):
        """Тест наследования исключений."""
        # Все исключения должны наследоваться от Exception
        assert issubclass(PriceChangeException, Exception)
        assert issubclass(ApplicationGetException, Exception)
        assert issubclass(ApplicationSendException, Exception)
        assert issubclass(ValidationException, Exception)
        assert issubclass(ExternalServiceException, Exception)

    def test_application_exceptions_with_different_status_codes(self):
        """Тест исключений с разными status_code."""
        test_cases = [
            (400, "Bad Request"),
            (401, "Unauthorized"),
            (403, "Forbidden"),
            (404, "Not Found"),
            (500, "Internal Server Error"),
            (503, "Service Unavailable"),
        ]

        for status_code, detail in test_cases:
            # Тест ApplicationGetException
            with pytest.raises(ApplicationGetException) as exc_info:
                raise ApplicationGetException(status_code=status_code, detail=detail)

            assert exc_info.value.status_code == status_code
            assert exc_info.value.detail == detail

            # Тест ApplicationSendException
            with pytest.raises(ApplicationSendException) as exc_info:
                raise ApplicationSendException(status_code=status_code, detail=detail)

            assert exc_info.value.status_code == status_code
            assert exc_info.value.detail == detail

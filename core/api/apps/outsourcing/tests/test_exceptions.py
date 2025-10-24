"""
Модульные тесты для модуля исключений аутсорсинга.
"""

import pytest

from core.api.apps.outsourcing.exceptions import (
    OutsourcingBadStatusException,
    OutsourcingErrorCheckBNSException,
    OutsourcingExcelValidateException,
    OutsourcingException,
    OutsourcingManyPassportException,
    OutsourcingNotValidExcelException,
)


class TestOutsourcingExceptions:
    """Тестовый класс для классов исключений аутсорсинга."""

    def test_outsourcing_exception_basic(self) -> None:
        """Тестирует базовую функциональность OutsourcingException."""
        message = "Тестовое сообщение об ошибке"
        exception = OutsourcingException(message)

        assert str(exception) == message
        assert isinstance(exception, Exception)

    def test_outsourcing_exception_multiple_args(self) -> None:
        """Тестирует OutsourcingException с несколькими аргументами."""
        messages = ["Ошибка 1", "Ошибка 2", "Ошибка 3"]
        exception = OutsourcingException(*messages)

        assert exception.args == tuple(messages)

    def test_outsourcing_bad_status_exception(self) -> None:
        """Тестирует функциональность OutsourcingBadStatusException."""
        message = "У сотрудника плохой статус"
        exception = OutsourcingBadStatusException(message)

        assert str(exception) == message
        assert isinstance(exception, OutsourcingException)

    def test_outsourcing_many_passport_exception(self) -> None:
        """Тестирует функциональность OutsourcingManyPassportException."""
        message = "Найдено несколько записей паспорта"
        exception = OutsourcingManyPassportException(message)

        assert str(exception) == message
        assert isinstance(exception, OutsourcingException)

    def test_outsourcing_error_check_bns_exception(self) -> None:
        """Тестирует функциональность OutsourcingErrorCheckBNSException."""
        message = "Ошибка проверки сервиса НБС"
        exception = OutsourcingErrorCheckBNSException(message)

        assert str(exception) == message
        assert isinstance(exception, OutsourcingException)

    def test_outsourcing_not_valid_excel_exception(self) -> None:
        """Тестирует функциональность OutsourcingNotValidExcelException."""
        message = "Недопустимые данные Excel"
        exception = OutsourcingNotValidExcelException(message)

        assert str(exception) == message
        assert isinstance(exception, OutsourcingException)

    def test_outsourcing_excel_validate_exception_with_default_message(self) -> None:
        """Тестирует OutsourcingExcelValidateException с сообщением по умолчанию."""
        exception = OutsourcingExcelValidateException()

        assert str(exception) == "Не заполнены все обязательные поля"
        assert isinstance(exception, OutsourcingException)

    def test_outsourcing_excel_validate_exception_with_custom_message(self) -> None:
        """Тестирует OutsourcingExcelValidateException с пользовательским сообщением."""
        custom_message = "Пользовательская ошибка валидации"
        exception = OutsourcingExcelValidateException(custom_message)

        assert str(exception) == custom_message
        assert isinstance(exception, OutsourcingException)

    def test_outsourcing_excel_validate_exception_with_multiple_args(self) -> None:
        """Тестирует OutsourcingExcelValidateException с несколькими аргументами."""
        messages = ["Ошибка 1", "Ошибка 2"]

        exception = OutsourcingExcelValidateException(*messages)

        assert exception.args == tuple(messages)
        assert isinstance(exception, OutsourcingException)

    def test_all_exceptions_inheritance(self) -> None:
        """Тестирует наследование всех пользовательских исключений от OutsourcingException."""
        assert issubclass(OutsourcingBadStatusException, OutsourcingException)
        assert issubclass(OutsourcingManyPassportException, OutsourcingException)
        assert issubclass(OutsourcingErrorCheckBNSException, OutsourcingException)
        assert issubclass(OutsourcingNotValidExcelException, OutsourcingException)
        assert issubclass(OutsourcingExcelValidateException, OutsourcingException)

    def test_exception_can_be_raised_and_caught(self) -> None:
        """Тестирует правильное генерацию и перехват исключений."""
        # Тестируем OutsourcingException
        with pytest.raises(OutsourcingException):
            raise OutsourcingException("Тестовое сообщение")

        # Тестируем OutsourcingBadStatusException
        with pytest.raises(OutsourcingBadStatusException):
            raise OutsourcingBadStatusException("Плохой статус")

        # Тестируем OutsourcingManyPassportException
        with pytest.raises(OutsourcingManyPassportException):
            raise OutsourcingManyPassportException("Много паспортов")

        # Тестируем OutsourcingErrorCheckBNSException
        with pytest.raises(OutsourcingErrorCheckBNSException):
            raise OutsourcingErrorCheckBNSException("Ошибка проверки НБС")

        # Тестируем OutsourcingNotValidExcelException
        with pytest.raises(OutsourcingNotValidExcelException):
            raise OutsourcingNotValidExcelException("Недопустимый Excel")

        # Тестируем OutsourcingExcelValidateException
        with pytest.raises(OutsourcingExcelValidateException):
            raise OutsourcingExcelValidateException("Ошибка валидации")

    def test_exception_inheritance_chain(self) -> None:
        """Тестирует возможность перехвата пользовательских исключений как базового OutsourcingException."""
        # Все пользовательские исключения должны перехватываться как OutsourcingException

        with pytest.raises(OutsourcingException):
            raise OutsourcingBadStatusException("Плохой статус")

        with pytest.raises(OutsourcingException):
            raise OutsourcingManyPassportException("Много паспортов")

        with pytest.raises(OutsourcingException):
            raise OutsourcingErrorCheckBNSException("Ошибка НБС")

        with pytest.raises(OutsourcingException):
            raise OutsourcingNotValidExcelException("Недопустимый Excel")

        with pytest.raises(OutsourcingException):
            raise OutsourcingExcelValidateException("Ошибка валидации")

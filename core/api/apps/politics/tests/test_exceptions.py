"""
Unit-тесты для исключений Politics

Запуск тестов:
python -m pytest core/api/apps/politics/tests/test_exceptions.py --cov=core.api.apps.politics.exceptions \
--cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
"""

import pytest

from core.api.apps.politics.exceptions import PoliticsException


class TestPoliticsException:
    """
    Тесты для PoliticsException

    Запуск тестов этого класса:
    python -m pytest core/api/apps/politics/tests/test_exceptions.py::TestPoliticsException \
    --cov=core.api.apps.politics.exceptions --cov-report=html --cov-report=term \
    --cov-config=.coveragerc --junit-xml=junit.xml
    """

    def test_politics_exception_creation(self):
        """Тест создания PoliticsException"""
        # Arrange
        message = "Тестовая ошибка"

        # Act
        exception = PoliticsException(message)

        # Assert
        assert isinstance(exception, Exception)
        assert str(exception) == message

    def test_politics_exception_raise(self):
        """Тест выброса PoliticsException"""
        # Arrange
        message = "Ошибка политики"

        # Act & Assert
        with pytest.raises(PoliticsException) as exc_info:
            raise PoliticsException(message)

        assert str(exc_info.value) == message

    def test_politics_exception_with_empty_message(self):
        """Тест создания PoliticsException с пустым сообщением"""
        # Arrange & Act
        exception = PoliticsException("")

        # Assert
        assert str(exception) == ""

    def test_politics_exception_inheritance(self):
        """Тест наследования PoliticsException от Exception"""
        # Arrange & Act
        exception = PoliticsException("Test")

        # Assert
        assert isinstance(exception, Exception)
        assert issubclass(PoliticsException, Exception)

    def test_politics_exception_catch_as_exception(self):
        """Тест перехвата PoliticsException как общего Exception"""
        # Arrange
        message = "Тестовая ошибка"

        # Act & Assert
        try:
            raise PoliticsException(message)
        except Exception as e:
            assert isinstance(e, PoliticsException)
            assert str(e) == message

    def test_politics_exception_with_multiple_args(self):
        """Тест создания PoliticsException с несколькими аргументами"""
        # Arrange
        arg1 = "Ошибка"
        arg2 = "Детали ошибки"

        # Act
        exception = PoliticsException(arg1, arg2)

        # Assert
        assert exception.args == (arg1, arg2)

    def test_politics_exception_repr(self):
        """Тест строкового представления PoliticsException"""
        # Arrange
        message = "Тестовая ошибка"
        exception = PoliticsException(message)

        # Act
        repr_str = repr(exception)

        # Assert
        assert "PoliticsException" in repr_str
        assert message in repr_str

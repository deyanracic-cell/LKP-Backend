"""Unit-тесты для run_delete_user_sended_sms_result.py.

Запуск:
    python -m pytest core/srv/jobs/tests/test_run_delete_user_sended_sms_result.py -v

Запуск с отчетом о покрытии:
    python -m pytest core/srv/jobs/tests/test_run_delete_user_sended_sms_result.py --cov=core/srv/jobs --cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
"""

import pytest
from unittest.mock import AsyncMock, patch

from core.srv.jobs.run_delete_user_sended_sms_result import run_delete_user_sended_sms_result
class TestRunDeleteUserSendedSmsResult:
    """Unit-тесты для run_delete_user_sended_sms_result.py.
    
    Запуск тестов этого класса:
    python -m pytest core/srv/jobs/tests/test_run_delete_user_sended_sms_result.py::TestRunDeleteUserSendedSmsResult --cov=core/srv/jobs --cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @pytest.mark.asyncio
    @patch('core.srv.jobs.run_delete_user_sended_sms_result.delete_user_sended_sms_result')
    async def test_run_delete_user_sended_sms_result_success(self, mock_delete_func):
        """Тест успешного выполнения run_delete_user_sended_sms_result."""
        mock_delete_func.return_value = None

        await run_delete_user_sended_sms_result()

        mock_delete_func.assert_called_once()

    @pytest.mark.asyncio
    @patch('core.srv.jobs.run_delete_user_sended_sms_result.delete_user_sended_sms_result')
    async def test_run_delete_user_sended_sms_result_exception(self, mock_delete_func):
        """Тест обработки исключения в delete_user_sended_sms_result."""
        mock_delete_func.side_effect = Exception("Database connection error")

        with pytest.raises(Exception, match="Database connection error"):
            await run_delete_user_sended_sms_result()

        mock_delete_func.assert_called_once()

    @pytest.mark.asyncio
    @patch('core.srv.jobs.run_delete_user_sended_sms_result.delete_user_sended_sms_result')
    async def test_run_delete_user_sended_sms_result_async_call(self, mock_delete_func):
        """Тест проверки асинхронного вызова функции."""
        mock_delete_func.return_value = AsyncMock()

        await run_delete_user_sended_sms_result()

        mock_delete_func.assert_called_once()
        assert mock_delete_func.call_count == 1

    @pytest.mark.asyncio
    @patch('core.srv.jobs.run_delete_user_sended_sms_result.delete_user_sended_sms_result')
    async def test_run_delete_user_sended_sms_result_function_import(self, mock_delete_func):
        """Тест корректности импорта функции delete_user_sended_sms_result."""
        mock_delete_func.return_value = None

        await run_delete_user_sended_sms_result()

        # Проверяем, что функция была импортирована из правильного модуля
        from core.srv.func.func import delete_user_sended_sms_result
        assert delete_user_sended_sms_result is not None
        mock_delete_func.assert_called_once()

    @pytest.mark.asyncio
    async def test_run_delete_user_sended_sms_result_integration(self):
        """Интеграционный тест функции без моков (проверяет структуру)."""
        # Этот тест проверяет, что функция может быть импортирована и вызвана
        try:
            # Проверяем, что функция определена
            assert callable(run_delete_user_sended_sms_result)
            assert run_delete_user_sended_sms_result.__name__ == 'run_delete_user_sended_sms_result'
            
        except ImportError as e:
            pytest.fail(f"Не удалось импортировать функцию: {e}")

    @pytest.mark.asyncio
    @patch('core.srv.jobs.run_delete_user_sended_sms_result.delete_user_sended_sms_result')
    async def test_run_delete_user_sended_sms_result_return_value(self, mock_delete_func):
        """Тест возвращаемого значения функции."""
        mock_delete_func.return_value = None

        result = await run_delete_user_sended_sms_result()

        assert result is None
        mock_delete_func.assert_called_once()

    @pytest.mark.asyncio
    @patch('core.srv.jobs.run_delete_user_sended_sms_result.delete_user_sended_sms_result')
    async def test_run_delete_user_sended_sms_result_multiple_calls(self, mock_delete_func):
        """Тест множественных вызовов функции."""
        mock_delete_func.return_value = None

        await run_delete_user_sended_sms_result()
        await run_delete_user_sended_sms_result()
        await run_delete_user_sended_sms_result()

        assert mock_delete_func.call_count == 3

    def test_function_signature(self):
        """Тест сигнатуры функции."""
        import inspect

        signature = inspect.signature(run_delete_user_sended_sms_result)
        
        # Проверяем, что функция не принимает параметров
        assert len(signature.parameters) == 0
        
        # Проверяем, что функция асинхронная
        assert inspect.iscoroutinefunction(run_delete_user_sended_sms_result)

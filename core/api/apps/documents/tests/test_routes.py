"""
Unit-тесты для API роутов Documents

Запуск тестов:
python -m pytest core/api/apps/documents/tests/test_routes.py --cov=core.api.apps.documents.routes \
--cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
"""

from unittest.mock import AsyncMock, Mock

import pytest

from core.api.apps.documents.exceptions import DocumentsException
from core.api.apps.documents.routes import api_get_document
from core.api.apps.documents.schemas.responses import DocumentResponseData
from core.base.schemas.responses import ErrorResponseData


class TestDocumentsRoutes:
    """
    Тесты для роутов Documents API

    Запуск тестов этого класса:
    python -m pytest core/api/apps/documents/tests/test_routes.py::TestDocumentsRoutes \
    --cov=core.api.apps.documents.routes --cov-report=html --cov-report=term \
    --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @pytest.fixture
    def mock_service(self):
        """Создает mock DocumentsService для тестов"""
        return Mock()

    async def test_api_get_document_success_with_data(self, mock_service, mock_document_dict):
        """Тест успешного получения документа через API"""
        # Arrange
        mock_service.get_document = AsyncMock(return_value=mock_document_dict)

        # Act
        result = await api_get_document(code="confidentiality", service=mock_service)

        # Assert
        mock_service.get_document.assert_called_once_with("confidentiality")
        assert isinstance(result, DocumentResponseData)
        assert result.result_code == 0  # SuccessResponseData имеет result_code=0 по умолчанию
        assert result.data.title == "Соглашение о персональных данных"
        assert result.data.innerHTML == "<p>Контент соглашения</p>"

    async def test_api_get_document_documents_exception(self, mock_service):
        """Тест обработки DocumentsException"""
        # Arrange
        error_message = "Ошибка при получении документа из БД"
        mock_service.get_document = AsyncMock(side_effect=DocumentsException(error_message))

        # Act
        result = await api_get_document(code="test", service=mock_service)

        # Assert
        mock_service.get_document.assert_called_once_with("test")
        assert isinstance(result, ErrorResponseData)
        assert result.result_code == 1
        assert error_message in result.messages

    async def test_api_get_document_with_code_parameter(self, mock_service, mock_document_dict):
        """Тест передачи параметра code в сервис"""
        # Arrange
        mock_service.get_document = AsyncMock(return_value=mock_document_dict)

        # Act
        await api_get_document(code="commercialSecret", service=mock_service)

        # Assert
        mock_service.get_document.assert_called_once_with("commercialSecret")

    async def test_api_get_document_response_structure(self, mock_service, mock_document_dict):
        """Тест структуры ответа API"""
        # Arrange
        mock_service.get_document = AsyncMock(return_value=mock_document_dict)

        # Act
        result = await api_get_document(code="test", service=mock_service)

        # Assert
        assert isinstance(result, DocumentResponseData)
        assert hasattr(result, "result_code")
        assert hasattr(result, "data")
        assert hasattr(result, "messages")
        assert result.result_code == 0

    async def test_api_get_document_with_empty_code(self, mock_service, mock_document_dict):
        """Тест запроса с пустым кодом"""
        # Arrange
        mock_service.get_document = AsyncMock(return_value=mock_document_dict)

        # Act
        result = await api_get_document(code="", service=mock_service)

        # Assert
        mock_service.get_document.assert_called_once_with("")
        assert isinstance(result, DocumentResponseData)

    async def test_api_get_document_multiple_calls(self, mock_service, mock_document_dict):
        """Тест множественных вызовов API"""
        # Arrange
        mock_service.get_document = AsyncMock(return_value=mock_document_dict)

        # Act
        result1 = await api_get_document(code="confidentiality", service=mock_service)
        result2 = await api_get_document(code="commercialSecret", service=mock_service)

        # Assert
        assert mock_service.get_document.call_count == 2
        assert isinstance(result1, DocumentResponseData)
        assert isinstance(result2, DocumentResponseData)
        assert result1.result_code == 0
        assert result2.result_code == 0

    async def test_api_get_document_with_special_characters_in_code(self, mock_service, mock_document_dict):
        """Тест запроса с специальными символами в коде"""
        # Arrange
        special_code = "test<script>alert('xss')</script>"
        mock_service.get_document = AsyncMock(return_value=mock_document_dict)

        # Act
        result = await api_get_document(code=special_code, service=mock_service)

        # Assert
        mock_service.get_document.assert_called_once_with(special_code)
        assert isinstance(result, DocumentResponseData)


class TestDocumentsRoutesErrorHandling:
    """
    Тесты обработки ошибок в роутах Documents

    Запуск тестов этого класса:
    python -m pytest core/api/apps/documents/tests/test_routes.py::TestDocumentsRoutesErrorHandling \
    --cov=core.api.apps.documents.routes --cov-report=html --cov-report=term \
    --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @pytest.fixture
    def mock_service(self):
        """Создает mock DocumentsService для тестов"""
        return Mock()

    async def test_error_response_format(self, mock_service):
        """Тест формата ответа при ошибке"""
        # Arrange
        mock_service.get_document = AsyncMock(side_effect=DocumentsException("Test error"))

        # Act
        result = await api_get_document(code="test", service=mock_service)

        # Assert
        assert isinstance(result, ErrorResponseData)
        assert result.result_code == 1
        assert isinstance(result.messages, tuple) or isinstance(result.messages, list)
        assert len(result.messages) > 0

    async def test_success_response_format(self, mock_service, mock_document_dict):
        """Тест формата успешного ответа"""
        # Arrange
        mock_service.get_document = AsyncMock(return_value=mock_document_dict)

        # Act
        result = await api_get_document(code="test", service=mock_service)

        # Assert
        assert isinstance(result, DocumentResponseData)
        assert result.result_code == 0
        assert hasattr(result.data, "title")
        assert hasattr(result.data, "innerHTML")

    async def test_exception_args_passed_to_error_response(self, mock_service):
        """Тест передачи аргументов исключения в ответ об ошибке"""
        # Arrange
        error_args = ("Ошибка 1", "Ошибка 2")
        mock_service.get_document = AsyncMock(side_effect=DocumentsException(*error_args))

        # Act
        result = await api_get_document(code="test", service=mock_service)

        # Assert
        assert isinstance(result, ErrorResponseData)
        # ErrorResponseData.messages это List[str], поэтому tuple конвертируется в list
        assert result.messages == list(error_args)


class TestDocumentsRoutesIntegration:
    """
    Интеграционные тесты для роутов Documents

    Запуск тестов этого класса:
    python -m pytest core/api/apps/documents/tests/test_routes.py::TestDocumentsRoutesIntegration \
    --cov=core.api.apps.documents.routes --cov-report=html --cov-report=term \
    --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @pytest.fixture
    def mock_service(self):
        """Создает mock DocumentsService для тестов"""
        return Mock()

    async def test_full_workflow_success(self, mock_service):
        """Тест полного успешного workflow"""
        # Arrange
        document_data = {
            "title": "Полный тест",
            "innerHTML": "<p>Контент полного теста</p>",
        }
        mock_service.get_document = AsyncMock(return_value=document_data)

        # Act
        result = await api_get_document(code="fulltest", service=mock_service)

        # Assert
        assert isinstance(result, DocumentResponseData)
        assert result.result_code == 0
        assert result.data.title == "Полный тест"
        assert result.data.innerHTML == "<p>Контент полного теста</p>"
        mock_service.get_document.assert_called_once_with("fulltest")

    async def test_full_workflow_error(self, mock_service):
        """Тест полного workflow с ошибкой"""
        # Arrange
        mock_service.get_document = AsyncMock(side_effect=DocumentsException("Полная ошибка"))

        # Act
        result = await api_get_document(code="errortest", service=mock_service)

        # Assert
        assert isinstance(result, ErrorResponseData)
        assert result.result_code == 1
        assert "Полная ошибка" in result.messages
        mock_service.get_document.assert_called_once_with("errortest")

    async def test_different_document_codes(self, mock_service):
        """Тест запросов разных документов по кодам"""
        # Arrange
        docs = {
            "confidentiality": {"title": "Конфиденциальность", "innerHTML": "<p>1</p>"},
            "commercialSecret": {"title": "Коммерческая тайна", "innerHTML": "<p>2</p>"},
            "documentsSupplier": {"title": "Документы поставщика", "innerHTML": "<p>3</p>"},
        }

        async def get_doc_side_effect(code):
            return docs.get(code, {})

        mock_service.get_document = AsyncMock(side_effect=get_doc_side_effect)

        # Act
        result1 = await api_get_document(code="confidentiality", service=mock_service)
        result2 = await api_get_document(code="commercialSecret", service=mock_service)
        result3 = await api_get_document(code="documentsSupplier", service=mock_service)

        # Assert
        assert result1.data.title == "Конфиденциальность"
        assert result2.data.title == "Коммерческая тайна"
        assert result3.data.title == "Документы поставщика"
        assert mock_service.get_document.call_count == 3

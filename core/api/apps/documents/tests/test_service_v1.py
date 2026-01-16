"""
Unit-тесты для сервиса Documents

Запуск тестов:
python -m pytest core/api/apps/documents/tests/test_service_v1.py --cov=core.api.apps.documents.service_v1 \
--cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
"""

from typing import List
from unittest.mock import AsyncMock, patch

import pytest

from core.api.apps.documents.models import Documents
from core.api.apps.documents.service_v1 import DocumentsService


class TestDocumentsService:
    """
    Тесты для DocumentsService

    Запуск тестов этого класса:
    python -m pytest core/api/apps/documents/tests/test_service_v1.py::TestDocumentsService \
    --cov=core.api.apps.documents.service_v1 --cov-report=html --cov-report=term \
    --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @pytest.fixture
    def service(self) -> DocumentsService:
        """Создает экземпляр DocumentsService для тестов"""
        return DocumentsService()

    @patch("core.api.apps.documents.service_v1.engine")
    async def test_get_document_success_with_data(
        self, mock_engine, service: DocumentsService, mock_document_item: Documents
    ):
        """Тест успешного получения документа по коду"""
        # Arrange
        mock_engine.find_one = AsyncMock(return_value=mock_document_item)

        # Act
        result = await service.get_document(code="confidentiality")

        # Assert
        mock_engine.find_one.assert_called_once_with(
            Documents, Documents.code == "confidentiality", Documents.enabled == True  # noqa
        )
        assert isinstance(result, dict)
        assert result["title"] == "Соглашение о персональных данных"
        assert result["innerHTML"] == "<p>Контент соглашения о конфиденциальности</p>"

    @patch("core.api.apps.documents.service_v1.engine")
    async def test_get_document_not_found_returns_default(self, mock_engine, service: DocumentsService):
        """Тест возврата дефолтного документа когда документ не найден"""
        # Arrange
        mock_engine.find_one = AsyncMock(return_value=None)

        # Act
        result = await service.get_document(code="nonexistent")

        # Assert
        mock_engine.find_one.assert_called_once_with(
            Documents, Documents.code == "nonexistent", Documents.enabled == True  # noqa
        )
        assert isinstance(result, dict)
        # Проверяем дефолтное значение
        assert result["id"] == "commercialSecret"
        assert result["code"] == "commercialSecret"
        assert result["title"] == "Коммерческая тайна"

    @patch("core.api.apps.documents.service_v1.engine")
    async def test_get_document_with_none_code(self, mock_engine, service: DocumentsService):
        """Тест получения документа с None кодом"""
        # Arrange
        mock_engine.find_one = AsyncMock(return_value=None)

        # Act
        result = await service.get_document(code=None)

        # Assert
        mock_engine.find_one.assert_called_once_with(
            Documents, Documents.code == None, Documents.enabled == True  # noqa
        )
        assert isinstance(result, dict)
        assert result["code"] == "commercialSecret"

    @patch("core.api.apps.documents.service_v1.engine")
    async def test_get_document_with_attachments(
        self, mock_engine, service: DocumentsService, mock_document_item: Documents
    ):
        """Тест получения документа с вложениями"""
        # Arrange
        mock_engine.find_one = AsyncMock(return_value=mock_document_item)

        # Act
        result = await service.get_document(code="confidentiality")

        # Assert
        assert "attachments" in result
        assert len(result["attachments"]) == 1
        assert result["attachments"][0]["file_name"] == "document1.pdf"
        assert result["attachments"][0]["file_size"] == 102400

    @patch("core.api.apps.documents.service_v1.engine")
    async def test_get_document_only_enabled(self, mock_engine, service: DocumentsService):
        """Тест что возвращаются только активные (enabled=True) документы"""
        # Arrange
        # engine.find_one должен вызываться с фильтром enabled == True
        mock_engine.find_one = AsyncMock(return_value=None)

        # Act
        await service.get_document(code="test")

        # Assert
        mock_engine.find_one.assert_called_once_with(
            Documents, Documents.code == "test", Documents.enabled == True  # noqa
        )

    @patch("core.api.apps.documents.service_v1.engine")
    async def test_get_document_model_dump_called(
        self, mock_engine, service: DocumentsService, mock_document_item: Documents
    ):
        """Тест что вызывается model_dump для преобразования модели в словарь"""
        # Arrange
        mock_engine.find_one = AsyncMock(return_value=mock_document_item)

        # Act
        result = await service.get_document(code="confidentiality")

        # Assert
        # Результат должен быть словарем (результат model_dump)
        assert isinstance(result, dict)
        assert "id" in result
        assert "code" in result
        assert "title" in result
        assert "innerHTML" in result

    @patch("core.api.apps.documents.service_v1.engine")
    async def test_get_document_with_special_characters(self, mock_engine, service: DocumentsService):
        """Тест получения документа со специальными символами в контенте"""
        # Arrange
        document_special = Documents(
            id="1",
            code="test",
            title="Документ с <script>alert('XSS')</script>",
            innerHTML="<p>Контент с &amp; &lt; &gt; символами</p>",
            enabled=True,
            file_path="",
            attachments=[],
        )
        mock_engine.find_one = AsyncMock(return_value=document_special)

        # Act
        result = await service.get_document(code="test")

        # Assert
        # ПРИМЕЧАНИЕ: Санитизация HTML должна выполняться на фронтенде
        # Бэкенд возвращает данные как есть
        assert "<script>" in result["title"]
        assert "&amp;" in result["innerHTML"]

    @patch("core.api.apps.documents.service_v1.engine")
    async def test_get_document_empty_code_string(self, mock_engine, service: DocumentsService):
        """Тест получения документа с пустой строкой в коде"""
        # Arrange
        mock_engine.find_one = AsyncMock(return_value=None)

        # Act
        result = await service.get_document(code="")

        # Assert
        mock_engine.find_one.assert_called_once_with(Documents, Documents.code == "", Documents.enabled == True)  # noqa
        assert result["code"] == "commercialSecret"

    @patch("core.api.apps.documents.service_v1.engine")
    async def test_get_document_different_codes(
        self, mock_engine, service: DocumentsService, mock_document_list: List[Documents]
    ):
        """Тест получения разных документов по разным кодам"""
        # Arrange
        # Создаем словарь для простого доступа по коду
        docs_by_code = {doc.code: doc for doc in mock_document_list if doc.enabled}

        # Настраиваем моки для каждого конкретного вызова
        mock_engine.find_one = AsyncMock(
            side_effect=[
                docs_by_code.get("confidentiality"),  # первый вызов
                docs_by_code.get("commercialSecret"),  # второй вызов
                None,  # третий вызов (documentsSupplier отключен, вернется None)
            ]
        )

        # Act
        result1 = await service.get_document(code="confidentiality")
        result2 = await service.get_document(code="commercialSecret")
        result3 = await service.get_document(code="documentsSupplier")  # disabled

        # Assert
        assert result1["title"] == "Соглашение о персональных данных"
        assert result2["title"] == "Коммерческая тайна"
        # documentsSupplier отключен, вернется дефолт
        assert result3["code"] == "commercialSecret"


class TestDocumentsServiceDefaultBehavior:
    """
    Тесты дефолтного поведения DocumentsService

    Запуск тестов этого класса:
    python -m pytest core/api/apps/documents/tests/test_service_v1.py::TestDocumentsServiceDefaultBehavior \
    --cov=core.api.apps.documents.service_v1 --cov-report=html --cov-report=term \
    --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @pytest.fixture
    def service(self) -> DocumentsService:
        """Создает экземпляр DocumentsService для тестов"""
        return DocumentsService()

    @patch("core.api.apps.documents.service_v1.engine")
    async def test_default_document_structure(self, mock_engine, service: DocumentsService):
        """Тест структуры дефолтного документа"""
        # Arrange
        mock_engine.find_one = AsyncMock(return_value=None)

        # Act
        result = await service.get_document(code="any")

        # Assert
        assert result["id"] == "commercialSecret"
        assert result["code"] == "commercialSecret"
        assert result["title"] == "Коммерческая тайна"
        assert "innerHTML" in result or "background" in result

    @patch("core.api.apps.documents.service_v1.engine")
    async def test_default_document_always_same(self, mock_engine, service: DocumentsService):
        """Тест что дефолтный документ всегда одинаковый"""
        # Arrange
        mock_engine.find_one = AsyncMock(return_value=None)

        # Act
        result1 = await service.get_document(code="code1")
        result2 = await service.get_document(code="code2")
        result3 = await service.get_document(code="code3")

        # Assert
        assert result1["code"] == result2["code"] == result3["code"] == "commercialSecret"
        assert result1["title"] == result2["title"] == result3["title"] == "Коммерческая тайна"

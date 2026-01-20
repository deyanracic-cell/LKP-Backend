"""
Unit-тесты для схем Politics

Запуск тестов:
python -m pytest core/api/apps/politics/tests/test_schemas.py --cov=core.api.apps.politics.schemas \
--cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
"""

import pytest
from pydantic import ValidationError

from core.api.apps.politics.schemas.data import PoliticsData
from core.api.apps.politics.schemas.responses import PoliticsResponseData


class TestPoliticsDataSchema:
    """
    Тесты для схемы PoliticsData

    Запуск тестов этого класса:
    python -m pytest core/api/apps/politics/tests/test_schemas.py::TestPoliticsDataSchema \
    --cov=core.api.apps.politics.schemas --cov-report=html --cov-report=term \
    --cov-config=.coveragerc --junit-xml=junit.xml
    """

    def test_politics_data_valid_creation(self):
        """Тест создания валидного объекта PoliticsData"""
        # Arrange & Act
        politics_data = PoliticsData(
            title="Тестовая политика",
            innerHTML="<p>Контент</p>",
            attachments=[{"file_url": "/test.pdf", "file_name": "test.pdf"}],
        )

        # Assert
        assert politics_data.title == "Тестовая политика"
        assert politics_data.innerHTML == "<p>Контент</p>"
        assert len(politics_data.attachments) == 1
        assert politics_data.attachments[0]["file_url"] == "/test.pdf"

    def test_politics_data_with_empty_attachments(self):
        """Тест создания PoliticsData с пустыми вложениями"""
        # Arrange & Act
        politics_data = PoliticsData(
            title="Политика",
            innerHTML="<p>Контент</p>",
            attachments=[],
        )

        # Assert
        assert politics_data.attachments == []

    def test_politics_data_without_attachments(self):
        """Тест создания PoliticsData без указания attachments (default)"""
        # Arrange & Act
        politics_data = PoliticsData(
            title="Политика",
            innerHTML="<p>Контент</p>",
        )

        # Assert
        assert politics_data.attachments == []

    def test_politics_data_missing_title(self):
        """Тест ошибки при отсутствии обязательного поля title"""
        # Arrange & Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            PoliticsData(
                innerHTML="<p>Контент</p>",
                attachments=[],
            )

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("title",) and error["type"] == "missing" for error in errors)

    def test_politics_data_missing_innerHTML(self):
        """Тест ошибки при отсутствии обязательного поля innerHTML"""
        # Arrange & Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            PoliticsData(
                title="Политика",
                attachments=[],
            )

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("innerHTML",) and error["type"] == "missing" for error in errors)

    def test_politics_data_with_complex_attachments(self):
        """Тест создания PoliticsData с полными данными вложений"""
        # Arrange
        attachments = [
            {
                "file_url": "/media/politics/file1.pdf",
                "file_name": "document1.pdf",
                "uploaded_at": "2024-01-15T10:00:00",
                "file_size": 102400,
                "content_type": "application/pdf",
            },
            {
                "file_url": "/media/politics/file2.docx",
                "file_name": "document2.docx",
                "uploaded_at": "2024-01-16T11:00:00",
                "file_size": 204800,
                "content_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            },
        ]

        # Act
        politics_data = PoliticsData(
            title="Политика с вложениями",
            innerHTML="<p>Контент</p>",
            attachments=attachments,
        )

        # Assert
        assert len(politics_data.attachments) == 2
        assert politics_data.attachments[0]["file_size"] == 102400
        assert politics_data.attachments[1]["content_type"].startswith("application/vnd")

    def test_politics_data_serialization(self):
        """Тест сериализации PoliticsData в dict"""
        # Arrange
        politics_data = PoliticsData(
            title="Политика",
            innerHTML="<p>Контент</p>",
            attachments=[{"file_url": "/test.pdf"}],
        )

        # Act
        serialized = politics_data.model_dump()

        # Assert
        assert isinstance(serialized, dict)
        assert "title" in serialized
        assert "innerHTML" in serialized
        assert "attachments" in serialized
        assert serialized["title"] == "Политика"

    def test_politics_data_json_serialization(self):
        """Тест сериализации PoliticsData в JSON"""
        # Arrange
        politics_data = PoliticsData(
            title="Политика",
            innerHTML="<p>Контент</p>",
            attachments=[],
        )

        # Act
        json_str = politics_data.model_dump_json()

        # Assert
        assert isinstance(json_str, str)
        assert "Политика" in json_str
        assert "innerHTML" in json_str

    def test_politics_data_with_html_special_characters(self):
        """Тест обработки специальных символов в HTML"""
        # Arrange & Act
        politics_data = PoliticsData(
            title="Политика с <тэгами>",
            innerHTML="<p>Контент с &amp; &lt; &gt; символами</p>",
            attachments=[],
        )

        # Assert
        assert "<тэгами>" in politics_data.title
        assert "&amp;" in politics_data.innerHTML

    def test_politics_data_with_unicode(self):
        """Тест обработки Unicode символов"""
        # Arrange & Act
        politics_data = PoliticsData(
            title="Политика с эмодзи 🎉 и символами",
            innerHTML="<p>Контент с 日本語 和 中文</p>",
            attachments=[],
        )

        # Assert
        assert "🎉" in politics_data.title
        assert "日本語" in politics_data.innerHTML


class TestPoliticsResponseDataSchema:
    """
    Тесты для схемы PoliticsResponseData

    Запуск тестов этого класса:
    python -m pytest core/api/apps/politics/tests/test_schemas.py::TestPoliticsResponseDataSchema \
    --cov=core.api.apps.politics.schemas --cov-report=html --cov-report=term \
    --cov-config=.coveragerc --junit-xml=junit.xml
    """

    def test_politics_response_data_creation(self):
        """Тест создания валидного объекта PoliticsResponseData"""
        # Arrange
        politics_list = [
            PoliticsData(
                title="Политика 1",
                innerHTML="<p>Контент 1</p>",
                attachments=[],
            ),
            PoliticsData(
                title="Политика 2",
                innerHTML="<p>Контент 2</p>",
                attachments=[],
            ),
        ]

        # Act
        response = PoliticsResponseData(data=politics_list)

        # Assert
        assert response.result_code == 0  # SuccessResponseData default value
        assert len(response.data) == 2
        assert all(isinstance(item, PoliticsData) for item in response.data)

    def test_politics_response_data_empty_list(self):
        """Тест создания PoliticsResponseData с пустым списком"""
        # Arrange & Act
        response = PoliticsResponseData(data=[])

        # Assert
        assert response.result_code == 0
        assert response.data == []

    def test_politics_response_data_inherits_from_success_response(self):
        """Тест, что PoliticsResponseData наследуется от SuccessResponseData"""
        # Arrange
        politics_list = [
            PoliticsData(
                title="Политика",
                innerHTML="<p>Контент</p>",
                attachments=[],
            )
        ]

        # Act
        response = PoliticsResponseData(data=politics_list)

        # Assert
        assert hasattr(response, "result_code")
        assert hasattr(response, "messages")
        assert hasattr(response, "data")

    def test_politics_response_data_serialization(self):
        """Тест сериализации PoliticsResponseData"""
        # Arrange
        politics_list = [
            PoliticsData(
                title="Политика",
                innerHTML="<p>Контент</p>",
                attachments=[],
            )
        ]
        response = PoliticsResponseData(data=politics_list)

        # Act
        serialized = response.model_dump()

        # Assert
        assert isinstance(serialized, dict)
        assert "data" in serialized
        assert isinstance(serialized["data"], list)
        assert len(serialized["data"]) == 1


class TestPoliticsSchemaEdgeCases:
    """
    Тесты граничных случаев для схем Politics

    Запуск тестов этого класса:
    python -m pytest core/api/apps/politics/tests/test_schemas.py::TestPoliticsSchemaEdgeCases \
    --cov=core.api.apps.politics.schemas --cov-report=html --cov-report=term \
    --cov-config=.coveragerc --junit-xml=junit.xml
    """

    def test_politics_data_with_very_long_text(self):
        """Тест обработки очень длинных текстов"""
        # Arrange
        long_title = "А" * 10000
        long_html = "<p>" + "Б" * 100000 + "</p>"

        # Act
        politics_data = PoliticsData(
            title=long_title,
            innerHTML=long_html,
            attachments=[],
        )

        # Assert
        assert len(politics_data.title) == 10000
        assert len(politics_data.innerHTML) > 100000

    def test_politics_data_with_empty_strings(self):
        """Тест создания PoliticsData с пустыми строками"""
        # Arrange & Act
        politics_data = PoliticsData(
            title="",
            innerHTML="",
            attachments=[],
        )

        # Assert
        assert politics_data.title == ""
        assert politics_data.innerHTML == ""

    def test_politics_data_with_none_in_attachments(self):
        """Тест обработки None в списке attachments"""
        # Arrange & Act
        # Pydantic должен обработать это корректно или выдать ошибку
        politics_data = PoliticsData(
            title="Политика",
            innerHTML="<p>Контент</p>",
            attachments=[{"file_url": "/test.pdf"}, None, {"file_url": "/test2.pdf"}],
        )

        # Assert
        # В зависимости от настроек Pydantic, None может быть сохранен или отброшен
        assert len(politics_data.attachments) >= 2

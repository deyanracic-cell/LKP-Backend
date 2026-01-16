"""
Фикстуры для тестов модуля Documents

Запуск всех тестов модуля:
python -m pytest core/api/apps/documents/tests --cov=core.api.apps.documents \
--cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
"""

from typing import Any, Dict, List

import pytest

from core.api.apps.documents.models import Documents
from core.api.apps.documents.schemas.data import DocumentData


@pytest.fixture
def mock_document_item() -> Documents:
    """Создает тестовый документ с вложениями"""
    return Documents(
        id="1",
        code="confidentiality",
        title="Соглашение о персональных данных",
        enabled=True,
        innerHTML="<p>Контент соглашения о конфиденциальности</p>",
        file_path="/docs/old_file.pdf",
        attachments=[
            {
                "file_url": "http://localhost/docs/document1.pdf",
                "file_name": "document1.pdf",
                "uploaded_at": "2025-01-15T10:00:00",
                "file_size": 102400,
                "content_type": "application/pdf",
            }
        ],
    )


@pytest.fixture
def mock_document_list() -> List[Documents]:
    """Создает список тестовых документов"""
    return [
        Documents(
            id="1",
            code="confidentiality",
            title="Соглашение о персональных данных",
            enabled=True,
            innerHTML="<p>Контент 1</p>",
            file_path="",
            attachments=[
                {
                    "file_url": "http://localhost/docs/doc1.pdf",
                    "file_name": "doc1.pdf",
                    "uploaded_at": "2025-01-15T10:00:00",
                    "file_size": 1024,
                    "content_type": "application/pdf",
                }
            ],
        ),
        Documents(
            id="2",
            code="commercialSecret",
            title="Коммерческая тайна",
            enabled=True,
            innerHTML="<p>Контент 2</p>",
            file_path="",
            attachments=[],
        ),
        Documents(
            id="3",
            code="documentsSupplier",
            title="Документы для контрагента",
            enabled=False,  # Отключен
            innerHTML="<p>Контент 3</p>",
            file_path="",
            attachments=[],
        ),
    ]


@pytest.fixture
def mock_document_data() -> DocumentData:
    """Создает тестовую DocumentData схему"""
    return DocumentData(title="Тестовый документ", innerHTML="<p>Контент тестового документа</p>")


@pytest.fixture
def mock_document_dict() -> Dict[str, Any]:
    """Создает словарь с данными документа для model_dump"""
    return {
        "title": "Соглашение о персональных данных",
        "innerHTML": "<p>Контент соглашения</p>",
    }

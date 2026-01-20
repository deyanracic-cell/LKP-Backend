"""
Фикстуры для тестов модуля politics
"""

from datetime import datetime
from typing import List

import pytest

from core.api.apps.politics.schemas.data import PoliticsData
from core.base.models import Politics


@pytest.fixture
def mock_politics_item() -> Politics:
    """Возвращает mock объект Politics для тестов"""
    return Politics(
        title="Тестовая политика",
        innerHTML="<p>Контент политики</p>",
        date=datetime(2024, 1, 15, 10, 0, 0),
        enabled=True,
        attachments=[
            {
                "file_url": "/media/politics/file1.pdf",
                "file_name": "document1.pdf",
                "uploaded_at": "2024-01-15T10:00:00",
                "file_size": 102400,
                "content_type": "application/pdf",
            }
        ],
    )


@pytest.fixture
def mock_politics_list() -> List[Politics]:
    """Возвращает список mock объектов Politics для тестов"""
    return [
        Politics(
            title="Политика 1",
            innerHTML="<p>Контент 1</p>",
            date=datetime(2024, 1, 20, 10, 0, 0),
            enabled=True,
            attachments=[],
        ),
        Politics(
            title="Политика 2",
            innerHTML="<p>Контент 2</p>",
            date=datetime(2024, 1, 15, 10, 0, 0),
            enabled=True,
            attachments=[
                {
                    "file_url": "/media/file.pdf",
                    "file_name": "doc.pdf",
                    "uploaded_at": "2024-01-15T10:00:00",
                    "file_size": 1024,
                    "content_type": "application/pdf",
                }
            ],
        ),
        Politics(
            title="Политика 3",
            innerHTML="<p>Контент 3</p>",
            date=datetime(2024, 1, 10, 10, 0, 0),
            enabled=False,  # disabled
            attachments=[],
        ),
    ]


@pytest.fixture
def mock_politics_data() -> PoliticsData:
    """Возвращает mock объект PoliticsData для тестов"""
    return PoliticsData(
        title="Тестовая политика",
        innerHTML="<p>Контент политики</p>",
        attachments=[
            {
                "file_url": "/media/politics/file1.pdf",
                "file_name": "document1.pdf",
                "uploaded_at": "2024-01-15T10:00:00",
                "file_size": 102400,
                "content_type": "application/pdf",
            }
        ],
    )


@pytest.fixture
def mock_politics_data_list(mock_politics_data: PoliticsData) -> List[PoliticsData]:
    """Возвращает список mock объектов PoliticsData для тестов"""
    return [
        PoliticsData(
            title="Политика 1",
            innerHTML="<p>Контент 1</p>",
            attachments=[],
        ),
        mock_politics_data,
    ]

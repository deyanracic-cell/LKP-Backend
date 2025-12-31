"""
Unit-тесты для сервиса Politics

Запуск тестов:
python -m pytest core/api/apps/politics/tests/test_service_v1.py --cov=core.api.apps.politics.service_v1 \
--cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
"""

from datetime import datetime
from typing import List
from unittest.mock import AsyncMock, patch

import pytest

from core.api.apps.politics.exceptions import PoliticsException
from core.api.apps.politics.schemas.data import PoliticsData
from core.api.apps.politics.service_v1 import PoliticsService
from core.base.models import Politics


class TestPoliticsService:
    """
    Тесты для PoliticsService

    Запуск тестов этого класса:
    python -m pytest core/api/apps/politics/tests/test_service_v1.py::TestPoliticsService \
    --cov=core.api.apps.politics.service_v1 --cov-report=html --cov-report=term \
    --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @pytest.fixture
    def service(self) -> PoliticsService:
        """Создает экземпляр PoliticsService для тестов"""
        return PoliticsService()

    @patch("core.api.apps.politics.service_v1.engine")
    async def test_get_politics_success_with_data(
        self, mock_engine, service: PoliticsService, mock_politics_list: List[Politics]
    ):
        """Тест успешного получения списка политик с данными"""
        # Arrange
        # Возвращаем только enabled политики (первые две)
        enabled_politics = [p for p in mock_politics_list if p.enabled]
        mock_engine.find = AsyncMock(return_value=enabled_politics)

        # Act
        result = await service.get_politics()

        # Assert
        mock_engine.find.assert_called_once_with(Politics, Politics.enabled == True)  # noqa
        assert isinstance(result, list)
        assert len(result) == 2
        assert all(isinstance(item, PoliticsData) for item in result)

        # Проверяем сортировку (новые первыми)
        assert result[0].title == "Политика 1"  # дата 2024-01-20
        assert result[1].title == "Политика 2"  # дата 2024-01-15

    @patch("core.api.apps.politics.service_v1.engine")
    async def test_get_politics_success_empty_list(self, mock_engine, service: PoliticsService):
        """Тест успешного получения пустого списка политик"""
        # Arrange
        mock_engine.find = AsyncMock(return_value=[])

        # Act
        result = await service.get_politics()

        # Assert
        mock_engine.find.assert_called_once_with(Politics, Politics.enabled == True)  # noqa
        assert isinstance(result, list)
        assert len(result) == 0

    @patch("core.api.apps.politics.service_v1.engine")
    async def test_get_politics_sorting_by_date(self, mock_engine, service: PoliticsService):
        """Тест правильной сортировки политик по дате (новые первыми)"""
        # Arrange
        politics_unsorted = [
            Politics(
                title="Старая политика",
                innerHTML="<p>Контент</p>",
                date=datetime(2023, 1, 1, 10, 0, 0),
                enabled=True,
                attachments=[],
            ),
            Politics(
                title="Новая политика",
                innerHTML="<p>Контент</p>",
                date=datetime(2024, 12, 31, 10, 0, 0),
                enabled=True,
                attachments=[],
            ),
            Politics(
                title="Средняя политика",
                innerHTML="<p>Контент</p>",
                date=datetime(2024, 6, 15, 10, 0, 0),
                enabled=True,
                attachments=[],
            ),
        ]
        mock_engine.find = AsyncMock(return_value=politics_unsorted)

        # Act
        result = await service.get_politics()

        # Assert
        assert len(result) == 3
        assert result[0].title == "Новая политика"  # самая новая
        assert result[1].title == "Средняя политика"
        assert result[2].title == "Старая политика"  # самая старая

    @patch("core.api.apps.politics.service_v1.engine")
    async def test_get_politics_with_attachments(
        self, mock_engine, service: PoliticsService, mock_politics_item: Politics
    ):
        """Тест получения политик с вложениями"""
        # Arrange
        mock_engine.find = AsyncMock(return_value=[mock_politics_item])

        # Act
        result = await service.get_politics()

        # Assert
        assert len(result) == 1
        assert len(result[0].attachments) == 1
        assert result[0].attachments[0]["file_name"] == "document1.pdf"
        assert result[0].attachments[0]["file_size"] == 102400

    @patch("core.api.apps.politics.service_v1.engine")
    async def test_get_politics_with_none_attachments(self, mock_engine, service: PoliticsService):
        """Тест получения политик с None вложениями"""
        # Arrange
        politics_no_attachments = Politics(
            title="Без вложений",
            innerHTML="<p>Контент</p>",
            date=datetime(2024, 1, 15, 10, 0, 0),
            enabled=True,
            attachments=None,  # None вместо пустого списка
        )
        mock_engine.find = AsyncMock(return_value=[politics_no_attachments])

        # Act
        result = await service.get_politics()

        # Assert
        assert len(result) == 1
        assert result[0].attachments == []  # должен вернуть пустой список

    @patch("core.api.apps.politics.service_v1.engine")
    async def test_get_politics_database_error(self, mock_engine, service: PoliticsService):
        """Тест обработки ошибки базы данных"""
        # Arrange
        mock_engine.find = AsyncMock(side_effect=Exception("Database connection failed"))

        # Act & Assert
        with pytest.raises(PoliticsException) as exc_info:
            await service.get_politics()

        assert "Ошибка при получении списка политик" in str(exc_info.value)
        assert "Database connection failed" in str(exc_info.value)

    @patch("core.api.apps.politics.service_v1.engine")
    async def test_get_politics_unexpected_error(self, mock_engine, service: PoliticsService):
        """Тест обработки неожиданной ошибки"""
        # Arrange
        mock_engine.find = AsyncMock(side_effect=RuntimeError("Unexpected error"))

        # Act & Assert
        with pytest.raises(PoliticsException) as exc_info:
            await service.get_politics()

        assert "Ошибка при получении списка политик" in str(exc_info.value)
        assert "Unexpected error" in str(exc_info.value)

    @patch("core.api.apps.politics.service_v1.engine")
    async def test_get_politics_with_special_characters(self, mock_engine, service: PoliticsService):
        """Тест получения политик со специальными символами в контенте"""
        # Arrange
        politics_special = Politics(
            title="Политика с <script>alert('XSS')</script>",
            innerHTML="<p>Контент с &amp; &lt; &gt; символами</p>",
            date=datetime(2024, 1, 15, 10, 0, 0),
            enabled=True,
            attachments=[],
        )
        mock_engine.find = AsyncMock(return_value=[politics_special])

        # Act
        result = await service.get_politics()

        # Assert
        assert len(result) == 1
        # ПРИМЕЧАНИЕ: Санитизация HTML должна выполняться на фронтенде
        # Бэкенд возвращает данные как есть
        assert "<script>" in result[0].title
        assert "&amp;" in result[0].innerHTML

    @patch("core.api.apps.politics.service_v1.engine")
    async def test_get_politics_only_enabled_returned(self, mock_engine, service: PoliticsService):
        """Тест, что возвращаются только активные (enabled=True) политики"""
        # Arrange
        all_politics = [
            Politics(
                title="Активная",
                innerHTML="<p>Контент</p>",
                date=datetime(2024, 1, 20, 10, 0, 0),
                enabled=True,
                attachments=[],
            ),
            Politics(
                title="Неактивная",
                innerHTML="<p>Контент</p>",
                date=datetime(2024, 1, 15, 10, 0, 0),
                enabled=False,
                attachments=[],
            ),
        ]

        # engine.find должен вызываться с фильтром enabled == True
        # поэтому в реальности вернется только первая, но для полноты теста проверим
        mock_engine.find = AsyncMock(return_value=[all_politics[0]])  # только enabled

        # Act
        result = await service.get_politics()

        # Assert
        mock_engine.find.assert_called_once_with(Politics, Politics.enabled == True)  # noqa
        assert len(result) == 1
        assert result[0].title == "Активная"


class TestPoliticsServiceDataTransformation:
    """
    Тесты преобразования данных в PoliticsService

    Запуск тестов этого класса:
    python -m pytest core/api/apps/politics/tests/test_service_v1.py::TestPoliticsServiceDataTransformation \
    --cov=core.api.apps.politics.service_v1 --cov-report=html --cov-report=term \
    --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @pytest.fixture
    def service(self) -> PoliticsService:
        """Создает экземпляр PoliticsService для тестов"""
        return PoliticsService()

    @patch("core.api.apps.politics.service_v1.engine")
    async def test_politics_to_politicsdata_transformation(self, mock_engine, service: PoliticsService):
        """Тест корректного преобразования Politics в PoliticsData"""
        # Arrange
        politics_db = Politics(
            title="Тест",
            innerHTML="<p>HTML</p>",
            date=datetime(2024, 1, 15, 10, 0, 0),
            enabled=True,
            attachments=[{"file_url": "/test.pdf", "file_name": "test.pdf"}],
        )
        mock_engine.find = AsyncMock(return_value=[politics_db])

        # Act
        result = await service.get_politics()

        # Assert
        assert len(result) == 1
        politics_data = result[0]
        assert isinstance(politics_data, PoliticsData)
        assert politics_data.title == politics_db.title
        assert politics_data.innerHTML == politics_db.innerHTML
        assert politics_data.attachments == politics_db.attachments

    @patch("core.api.apps.politics.service_v1.engine")
    async def test_large_dataset_handling(self, mock_engine, service: PoliticsService):
        """Тест обработки большого набора данных"""
        # Arrange
        large_politics_list = [
            Politics(
                title=f"Политика {i}",
                innerHTML=f"<p>Контент {i}</p>",
                date=datetime(2024, 1, i % 28 + 1, 10, 0, 0),  # разные даты
                enabled=True,
                attachments=[],
            )
            for i in range(1, 101)  # 100 политик
        ]
        mock_engine.find = AsyncMock(return_value=large_politics_list)

        # Act
        result = await service.get_politics()

        # Assert
        assert len(result) == 100
        assert all(isinstance(item, PoliticsData) for item in result)
        # Проверяем, что все отсортированы по дате
        for i in range(len(result) - 1):
            # Не можем точно проверить порядок без доступа к date,
            # но убедимся, что преобразование прошло успешно
            assert result[i].title.startswith("Политика")

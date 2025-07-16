"""Тесты для RedisCacheService."""

import json
from unittest.mock import AsyncMock, Mock, patch
from typing import Dict, List, TYPE_CHECKING

import pytest
import aioredis
from pydantic.v1.json import pydantic_encoder

from core.api.apps.form_supplier.service_v1 import RedisCacheService

if TYPE_CHECKING:
    from _pytest.capture import CaptureFixture
    from _pytest.fixtures import FixtureRequest
    from _pytest.logging import LogCaptureFixture
    from _pytest.monkeypatch import MonkeyPatch
    from pytest_mock.plugin import MockerFixture


class TestRedisCacheService:
    """Тестирование методов RedisCacheService."""

    @pytest.fixture
    def mock_cache(self) -> Mock:
        """Мок кэша Redis."""
        cache = Mock()
        cache.redis = AsyncMock()
        return cache

    @pytest.fixture
    def service(self, mock_cache: Mock) -> RedisCacheService:
        """Создание экземпляра RedisCacheService с замокированными зависимостями."""
        return RedisCacheService(
            cache=mock_cache,
            expires_in=3600  # 1 час
        )

    @pytest.fixture
    def sample_transport_cities(self) -> List[Dict]:
        """Создание примера списка транспортных городов."""
        return [
            {"id": "1", "name": "Москва", "region": "Московская область"},
            {"id": "2", "name": "Санкт-Петербург", "region": "Ленинградская область"},
            {"id": "3", "name": "Екатеринбург", "region": "Свердловская область"},
        ]

    def test_service_initialization(self, mock_cache: Mock):
        """Тест правильной инициализации сервиса."""
        expires_in = 7200  # 2 часа
        service = RedisCacheService(cache=mock_cache, expires_in=expires_in)

        assert service.cache == mock_cache
        assert service.expires_in == expires_in
        assert service._key == "lkp:transport_cities"

    @pytest.mark.asyncio
    async def test_get_transport_cities_success(
        self,
        service: RedisCacheService,
        sample_transport_cities: List[Dict],
        mock_cache: Mock
    ):
        """Тест успешного получения транспортных городов из кэша."""
        # Мокаем Redis для возврата закэшированных данных
        cached_data = json.dumps(sample_transport_cities, default=pydantic_encoder)
        mock_cache.redis.get.return_value = cached_data

        result = await service.get_transport_cities()

        assert result == sample_transport_cities
        mock_cache.redis.get.assert_called_once_with("lkp:transport_cities")

    @pytest.mark.asyncio
    async def test_get_transport_cities_cache_miss(
        self,
        service: RedisCacheService,
        mock_cache: Mock
    ):
        """Тест получения транспортных городов когда кэш пуст."""
        # Мокаем Redis для возврата None (кэш пуст)
        mock_cache.redis.get.return_value = None

        result = await service.get_transport_cities()

        assert result is None
        mock_cache.redis.get.assert_called_once_with("lkp:transport_cities")

    @pytest.mark.asyncio
    async def test_get_transport_cities_connection_error(
        self,
        service: RedisCacheService,
        mock_cache: Mock
    ):
        """Тест обработки ошибки подключения к Redis при получении данных."""
        # Мокаем исключение подключения
        mock_cache.redis.get.side_effect = aioredis.exceptions.ConnectionError("Connection failed")

        result = await service.get_transport_cities()

        assert result is None

    @pytest.mark.asyncio
    async def test_get_transport_cities_general_exception(
        self,
        service: RedisCacheService,
        mock_cache: Mock
    ):
        """Тест обработки общего исключения при получении данных из Redis."""
        # Мокаем общее исключение
        mock_cache.redis.get.side_effect = Exception("Unexpected error")

        result = await service.get_transport_cities()

        assert result is None

    @pytest.mark.asyncio
    async def test_get_transport_cities_invalid_json(
        self,
        service: RedisCacheService,
        mock_cache: Mock
    ):
        """Тест обработки невалидного JSON в кэше."""
        # Мокаем возврат невалидного JSON
        mock_cache.redis.get.return_value = "invalid json data"

        with pytest.raises(json.JSONDecodeError):
            await service.get_transport_cities()

    @pytest.mark.asyncio
    async def test_set_transport_cities_success(
        self,
        service: RedisCacheService,
        sample_transport_cities: List[Dict],
        mock_cache: Mock
    ):
        """Тест успешного сохранения транспортных городов в кэш."""
        mock_cache.redis.setex = AsyncMock()

        await service.set_transport_cities(sample_transport_cities)

        # Проверяем, что данные сериализованы и сохранены с правильным TTL
        expected_data = json.dumps(sample_transport_cities, default=pydantic_encoder)
        mock_cache.redis.setex.assert_called_once_with(
            "lkp:transport_cities",
            3600,  # expires_in
            expected_data
        )

    @pytest.mark.asyncio
    async def test_set_transport_cities_connection_error(
        self,
        service: RedisCacheService,
        sample_transport_cities: List[Dict],
        mock_cache: Mock
    ):
        """Тест обработки ошибки подключения к Redis при сохранении данных."""
        # Мокаем исключение подключения
        mock_cache.redis.setex = AsyncMock(side_effect=aioredis.exceptions.ConnectionError("Connection failed"))

        # Метод должен не падать, а тихо обрабатывать ошибку
        await service.set_transport_cities(sample_transport_cities)

        # Проверяем, что вызов все равно был сделан
        mock_cache.redis.setex.assert_called_once()

    @pytest.mark.asyncio
    async def test_set_transport_cities_general_exception(
        self,
        service: RedisCacheService,
        sample_transport_cities: List[Dict],
        mock_cache: Mock
    ):
        """Тест обработки общего исключения при сохранении данных в Redis."""
        # Мокаем общее исключение
        mock_cache.redis.setex = AsyncMock(side_effect=Exception("Unexpected error"))

        # Метод должен не падать, а тихо обрабатывать ошибку
        await service.set_transport_cities(sample_transport_cities)

        # Проверяем, что вызов все равно был сделан
        mock_cache.redis.setex.assert_called_once()

    @pytest.mark.asyncio
    async def test_set_transport_cities_empty_list(
        self,
        service: RedisCacheService,
        mock_cache: Mock
    ):
        """Тест сохранения пустого списка городов."""
        empty_list = []
        mock_cache.redis.setex = AsyncMock()

        await service.set_transport_cities(empty_list)

        expected_data = json.dumps(empty_list, default=pydantic_encoder)
        mock_cache.redis.setex.assert_called_once_with(
            "lkp:transport_cities",
            3600,
            expected_data
        )

    @pytest.mark.asyncio
    async def test_set_transport_cities_complex_data(
        self,
        service: RedisCacheService,
        mock_cache: Mock
    ):
        """Тест сохранения сложных данных с различными типами."""
        complex_cities = [
            {
                "id": "1",
                "name": "Москва",
                "coordinates": {"lat": 55.7558, "lon": 37.6176},
                "population": 12_692_466,
                "is_capital": True,
                "districts": ["ЦАО", "СВАО", "ЮАО"],
                "metadata": None
            }
        ]
        mock_cache.redis.setex = AsyncMock()

        await service.set_transport_cities(complex_cities)

        # Проверяем, что сложные данные правильно сериализованы
        expected_data = json.dumps(complex_cities, default=pydantic_encoder)
        mock_cache.redis.setex.assert_called_once_with(
            "lkp:transport_cities",
            3600,
            expected_data
        )

    @pytest.mark.asyncio
    async def test_get_set_roundtrip(
        self,
        service: RedisCacheService,
        sample_transport_cities: List[Dict],
        mock_cache: Mock
    ):
        """Тест полного цикла сохранение -> получение данных."""
        # Сначала сохраняем данные
        mock_cache.redis.setex = AsyncMock()
        await service.set_transport_cities(sample_transport_cities)

        # Затем мокаем получение этих же данных
        cached_data = json.dumps(sample_transport_cities, default=pydantic_encoder)
        mock_cache.redis.get.return_value = cached_data

        result = await service.get_transport_cities()

        # Проверяем, что данные соответствуют оригинальным
        assert result == sample_transport_cities

    @pytest.mark.asyncio
    async def test_cache_key_consistency(self, mock_cache: Mock):
        """Тест консистентности ключа кэша между операциями."""
        service = RedisCacheService(cache=mock_cache, expires_in=1800)
        
        # Тестируем, что ключ одинаковый для всех операций
        expected_key = "lkp:transport_cities"
        
        # Проверяем get
        mock_cache.redis.get.return_value = None
        await service.get_transport_cities()
        mock_cache.redis.get.assert_called_with(expected_key)
        
        # Проверяем set
        mock_cache.redis.setex = AsyncMock()
        await service.set_transport_cities([])
        call_args = mock_cache.redis.setex.call_args
        assert call_args[0][0] == expected_key  # Первый аргумент - ключ

    @pytest.mark.asyncio
    async def test_different_expires_in_values(self, mock_cache: Mock):
        """Тест различных значений времени жизни кэша."""
        test_data = [{"id": "1", "name": "Test"}]
        
        # Тестируем разные значения expires_in
        for expires_in in [60, 3600, 86400]:  # 1 минута, 1 час, 1 день
            service = RedisCacheService(cache=mock_cache, expires_in=expires_in)
            mock_cache.redis.setex = AsyncMock()
            
            await service.set_transport_cities(test_data)
            
            call_args = mock_cache.redis.setex.call_args
            assert call_args[0][1] == expires_in  # Второй аргумент - TTL

    @pytest.mark.asyncio
    async def test_unicode_data_handling(
        self,
        service: RedisCacheService,
        mock_cache: Mock
    ):
        """Тест обработки данных с Unicode символами."""
        unicode_cities = [
            {"id": "1", "name": "Москва", "description": "Столица России 🇷🇺"},
            {"id": "2", "name": "Ёкатеринбург", "region": "Свердловская область"},
            {"id": "3", "name": "Нижний Новгород", "note": "Город с мягким знаком ь"},
        ]
        
        mock_cache.redis.setex = AsyncMock()
        await service.set_transport_cities(unicode_cities)

        # Проверяем, что Unicode данные правильно сериализованы
        call_args = mock_cache.redis.setex.call_args
        # Проверяем, что в сохраненных данных есть Unicode символы (в виде escape-последовательностей)
        saved_data = call_args[0][2]
        assert "\\u041c\\u043e\\u0441\\u043a\\u0432\\u0430" in saved_data  # "Москва" в Unicode
        assert "\\ud83c\\uddf7\\ud83c\\uddfa" in saved_data or "🇷🇺" in saved_data  # Эмодзи России

    def test_cache_key_immutable(self, mock_cache: Mock):
        """Тест неизменности ключа кэша."""
        service1 = RedisCacheService(cache=mock_cache, expires_in=1000)
        service2 = RedisCacheService(cache=mock_cache, expires_in=2000)
        
        # Ключ должен быть одинаковым для всех экземпляров
        assert service1._key == service2._key == "lkp:transport_cities" 
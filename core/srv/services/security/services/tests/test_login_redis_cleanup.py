from unittest.mock import AsyncMock, Mock

import pytest

from core.srv.services.security.services.login import LoginService


class TestLoginServiceRedisCleanup:
    """Тесты для очистки Redis при удалении пользователя"""

    @pytest.mark.asyncio
    async def test_clear_failed_logins_by_login_success(self):
        """Успешная очистка всех failed login записей для логина"""
        mock_redis = Mock()
        mock_redis.scan = AsyncMock(
            side_effect=[
                (10, [b"security:failed_logins_web_testuser", b"security:failed_logins_mobile_testuser"]),
                (0, [b"security:failed_logins_api_testuser"]),
            ]
        )
        mock_redis.delete = AsyncMock(return_value=3)

        cache_container = Mock()
        cache_container.redis = mock_redis

        service = LoginService(cache_container, expires_in=3600)
        deleted_count = await service.clear_failed_logins_by_login("testuser")

        assert deleted_count == 6  # 3 + 3
        assert mock_redis.scan.call_count == 2
        assert mock_redis.delete.call_count == 2

    @pytest.mark.asyncio
    async def test_clear_failed_logins_by_login_no_keys(self):
        """Очистка когда нет ключей для логина"""
        mock_redis = Mock()
        mock_redis.scan = AsyncMock(return_value=(0, []))

        cache_container = Mock()
        cache_container.redis = mock_redis

        service = LoginService(cache_container, expires_in=3600)
        deleted_count = await service.clear_failed_logins_by_login("nonexistent")

        assert deleted_count == 0
        assert mock_redis.scan.call_count == 1
        mock_redis.delete.assert_not_called()

    @pytest.mark.asyncio
    async def test_clear_failed_logins_by_login_redis_error(self):
        """Graceful degradation при ошибке Redis"""
        import aioredis

        mock_redis = Mock()
        mock_redis.scan = AsyncMock(side_effect=aioredis.exceptions.ConnectionError())

        cache_container = Mock()
        cache_container.redis = mock_redis

        service = LoginService(cache_container, expires_in=3600)
        deleted_count = await service.clear_failed_logins_by_login("testuser")

        assert deleted_count == 0  # Возвращает 0 при ошибке

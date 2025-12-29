"""Тесты для BannersService."""

from unittest.mock import AsyncMock, patch

import pytest
from odmantic import ObjectId

from core.api.apps.auth.models import User
from core.api.apps.banners.exceptions import BannersException
from core.api.apps.banners.models import Banner
from core.api.apps.banners.service_v1 import BannersService


class TestBannersServiceGetBanners:
    """Тесты для метода get_banners."""

    async def test_get_banners_for_user_with_roles(
        self, banners_service: BannersService, mock_user: User, mock_banner: Banner
    ) -> None:
        """Тест успешного получения баннеров для пользователя с конкретными ролями.

        Args:
            banners_service: фикстура BannersService
            mock_user: мок пользователя
            mock_banner: мок баннера
        """
        with patch("core.api.apps.banners.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=[mock_banner])

            result = await banners_service.get_banners(mock_user)

            assert len(result) == 1
            assert result[0].title == "Test Banner"
            assert result[0].enabled is True

            # Проверка структуры запроса
            call_args = mock_engine.find.call_args
            query = call_args[0][1]
            assert query["enabled"] is True
            assert "$or" in query

    async def test_get_banners_without_user(
        self, banners_service: BannersService, mock_banner: Banner
    ) -> None:
        """Тест получения баннеров без пользователя (публичные баннеры).

        Args:
            banners_service: фикстура BannersService
            mock_banner: мок баннера
        """
        public_banner = Banner(
            id="507f1f77bcf86cd799439012",
            name="public_banner",
            title="Public Banner",
            background="#FFFFFF",
            innerHTML="<p>Public Description</p>",
            enabled=True,
            priority=2,
            roles=[],  # Публичный баннер без ролей
        )

        with patch("core.api.apps.banners.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=[public_banner])

            result = await banners_service.get_banners(user=None)

            assert len(result) == 1
            assert result[0].title == "Public Banner"

    async def test_get_banners_sorted_by_priority(
        self, banners_service: BannersService, mock_user: User
    ) -> None:
        """Тест сортировки баннеров по приоритету.

        Args:
            banners_service: фикстура BannersService
            mock_user: мок пользователя
        """
        banner1 = Banner(
            id="507f1f77bcf86cd799439013",
            name="banner_1",
            title="Banner 1",
            background="#FFFFFF",
            enabled=True,
            priority=3,
        )
        banner2 = Banner(
            id="507f1f77bcf86cd799439014",
            name="banner_2",
            title="Banner 2",
            background="#FFFFFF",
            enabled=True,
            priority=1,
        )

        with patch("core.api.apps.banners.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=[banner2, banner1])  # Уже отсортированы моком

            result = await banners_service.get_banners(mock_user)

            # Проверка параметра сортировки в вызове
            call_args = mock_engine.find.call_args
            assert "sort" in call_args[1]


class TestBannersServiceGetBanner:
    """Тесты для метода get_banner."""

    async def test_get_banner_success(
        self, banners_service: BannersService, mock_banner: Banner
    ) -> None:
        """Тест успешного получения одного баннера по ID.

        Args:
            banners_service: фикстура BannersService
            mock_banner: мок баннера
        """
        banner_id = str(mock_banner.id)

        with patch("core.api.apps.banners.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=mock_banner)

            # Не должно вызвать исключение
            await banners_service.get_banner(banner_id)

            mock_engine.find_one.assert_called_once()

    async def test_get_banner_not_found(self, banners_service: BannersService) -> None:
        """Тест ошибки при отсутствии баннера.

        Args:
            banners_service: фикстура BannersService
        """
        with patch("core.api.apps.banners.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=None)

            with pytest.raises(BannersException, match="Баннер с ID .* не определен"):
                await banners_service.get_banner("nonexistent_id")


class TestBannersServiceBannerSave:
    """Тесты для метода banner_save."""

    async def test_banner_save_success(
        self, banners_service: BannersService, mock_banner: Banner
    ) -> None:
        """Тест успешного сохранения баннера.

        Args:
            banners_service: фикстура BannersService
            mock_banner: мок баннера
        """
        with patch("core.api.apps.banners.service_v1.engine") as mock_engine:
            mock_engine.save = AsyncMock(return_value=mock_banner)

            result = await banners_service.banner_save(mock_banner)

            assert result == mock_banner
            mock_engine.save.assert_called_once_with(mock_banner)

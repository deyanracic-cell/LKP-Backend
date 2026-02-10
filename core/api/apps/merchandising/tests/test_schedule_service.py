"""Модульные тесты для MerchandiserScheduleService."""

from unittest.mock import AsyncMock
from uuid import UUID

import pytest

from core.api.apps.auth.models import User
from core.api.apps.merchandising.exceptions import ExternalServiceException
from core.api.apps.merchandising.schemas.schedule.body import ScheduleCreate, ScheduleUpdate
from core.api.apps.merchandising.schemas.schedule.data import (
    MerchandisersScheduleShortData,
    TemplateCreate,
    TemplateUpdate,
    TemplateWorkScheduleItem,
)
from core.api.apps.merchandising.services.v1.schedule import MerchandiserScheduleService
from core.srv.services.client_1c.services.client_1c import AbstractClient1c


class TestMerchandiserScheduleService:
    """Тестовый класс для MerchandiserScheduleService."""

    @pytest.fixture
    def service(self, mock_client_1c) -> MerchandiserScheduleService:
        """Создать экземпляр MerchandiserScheduleService для тестирования."""
        return MerchandiserScheduleService(_client1c=mock_client_1c, _base_url="/schedules")

    @pytest.fixture
    def mock_client_1c(self):
        mock = AsyncMock(spec=AbstractClient1c)
        mock.get = AsyncMock()
        mock.post = AsyncMock()
        mock.patch = AsyncMock()
        mock.update_user_guid = AsyncMock()
        return mock

    @pytest.mark.asyncio
    async def test_get_schedules_list_success(
        self,
        service: MerchandiserScheduleService,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест успешного получения списка графиков."""
        supplier_id = "11508"
        mock_response = {
            "data": {
                "list": [
                    {
                        "guid": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
                        "period": "ежедневно",
                        "status": "active",
                        "comment": "",
                        "number": "1",
                        "performance": "100",
                        "date": "2025-10-30",
                        "responsible": "Иванов И.И.",
                    }
                ],
                "size": 1,
            }
        }
        mock_client_1c.get.return_value = mock_response

        result, total = await service.get_schedules_list(
            start=0, size=20, filters="", sorts="", user=test_user, supplier_id=supplier_id
        )

        mock_client_1c.get.assert_called_once()
        assert len(result) == 1
        assert isinstance(result[0], MerchandisersScheduleShortData)
        assert result[0].guid == "a1b2c3d4-e5f6-7890-1234-567890abcdef"
        assert result[0].period == "ежедневно"
        assert result[0].status == "active"
        assert total == 1

    @pytest.mark.asyncio
    async def test_get_schedule_success(
        self,
        service: MerchandiserScheduleService,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест успешного получения данных графика."""
        guid = "a1b2c3d4-e5f6-7890-1234-567890abcdef"
        supplier_id = "11508"
        mock_response = {
            "error": 0,
            "data": {
                "guid": guid,
                "name": "График детальный",
                "days": ["mon", "tue"],
                "isActive": True,
            },
        }
        mock_client_1c.get.return_value = mock_response

        result = await service.get_schedule(guid=guid, user=test_user, supplier_id=supplier_id)

        mock_client_1c.get.assert_called_once()
        assert isinstance(result, dict)
        assert result["name"] == "График детальный"

    @pytest.mark.asyncio
    async def test_get_schedule_failure(
        self,
        service: MerchandiserScheduleService,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест ошибки при получении графика."""
        guid = "a1b2c3d4-e5f6-7890-1234-567890abcdef"
        supplier_id = "11508"
        mock_response = {
            "error": 1,
            "messages": ["График не найден"],
        }
        mock_client_1c.get.return_value = mock_response

        with pytest.raises(ExternalServiceException, match="При получении графика произошла ошибка"):
            await service.get_schedule(guid=guid, user=test_user, supplier_id=supplier_id)

    @pytest.mark.asyncio
    async def test_create_schedule_success(
        self,
        service: MerchandiserScheduleService,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест успешного создания графика."""
        body = ScheduleCreate(
            supplierId="11508",
            period="ежедневно",
            status="active",
            comment="Новый график",
            number="1",
            performance="100",
            date="2025-10-30",
            responsible="Иванов И.И.",
        )
        mock_client_1c.post.return_value = {"error": 0, "data": "created-guid"}
        result = await service.create_schedule(body=body, user=test_user)

        mock_client_1c.post.assert_called_once()
        assert result == "created-guid"

    @pytest.mark.asyncio
    async def test_create_schedule_failure(
        self,
        service: MerchandiserScheduleService,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест ошибки при создании графика."""
        body = ScheduleCreate(
            supplierId="11508",
            period="ежедневно",
            status="active",
            comment="Новый график",  # ← используйте comment как "имя", если нужно
            number="1",
            performance="100",
            date="2025-10-30",
            responsible="Иванов И.И.",
        )
        mock_client_1c.post.return_value = {"error": 1, "messages": ["Ошибка валидации"]}

        with pytest.raises(ExternalServiceException, match="При создании графика произошла ошибка"):
            await service.create_schedule(body=body, user=test_user)

    @pytest.mark.asyncio
    async def test_update_schedule_success(
        self,
        service: MerchandiserScheduleService,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест успешного обновления графика."""
        guid = "a1b2c3d4-e5f6-7890-1234-567890abcdef"
        body = ScheduleUpdate(
            guid=guid,
            supplierId="11508",
            period="ежедневно",
            status="active",
        )
        mock_client_1c.patch.return_value = {"error": 0, "data": "updated"}

        result = await service.update_schedule(guid=guid, body=body, user=test_user)

        mock_client_1c.patch.assert_called_once()
        assert result == "updated"

    @pytest.mark.asyncio
    async def test_update_schedule_failure(
        self,
        service: MerchandiserScheduleService,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест ошибки при обновлении графика."""
        guid = "a1b2c3d4-e5f6-7890-1234-567890abcdef"
        body = ScheduleUpdate(
            guid="a1b2c3d4-e5f6-7890-1234-567890abcdef",
            supplierId="11508",
            period="ежедневно",
            status="active",
        )
        mock_client_1c.patch.return_value = {"error": 1, "messages": ["Ошибка обновления"]}

        with pytest.raises(ExternalServiceException, match="При обновлении графика произошла ошибка"):
            await service.update_schedule(guid=guid, body=body, user=test_user)

    @pytest.mark.asyncio
    async def test_get_schedule_templates_list_success(
        self,
        service: MerchandiserScheduleService,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест успешного получения списка шаблонов графиков."""
        supplier_id = "11508"
        mock_response = {
            "error": 0,
            "data": [{"guid": "template-1", "name": "Шаблон 1"}],
        }
        mock_client_1c.get.return_value = mock_response

        result = await service.get_schedule_templates_list(supplier_id=supplier_id, user=test_user)

        mock_client_1c.get.assert_called_once()
        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0]["name"] == "Шаблон 1"

    @pytest.mark.asyncio
    async def test_create_schedule_template_success(
        self,
        service: MerchandiserScheduleService,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест успешного создания шаблона графика."""
        body = TemplateCreate(
            name="Новый шаблон",
            fillingMethod="ПоНеделям",
            workSchedule=[TemplateWorkScheduleItem(start="09:00", end="18:00")],
            supplier_id="11508",
        )
        supplier_id = "11508"
        mock_client_1c.post.return_value = {"error": 0, "data": {"guid": "new-template-guid"}}

        result = await service.create_schedule_template(body=body, user=test_user, supplier_id=supplier_id)

        mock_client_1c.post.assert_called_once()
        assert result["guid"] == "new-template-guid"

    @pytest.mark.asyncio
    async def test_get_schedule_template_success(
        self,
        service: MerchandiserScheduleService,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест успешного получения шаблона графика."""
        guid = UUID("a1b2c3d4-e5f6-7890-1234-567890abcdef")
        supplier_id = "11508"
        mock_response = {
            "error": 0,
            "data": {"guid": str(guid), "name": "Шаблон детальный"},
        }
        mock_client_1c.get.return_value = mock_response

        result = await service.get_schedule_template(guid=guid, user=test_user, supplier_id=supplier_id)

        mock_client_1c.get.assert_called_once()
        assert result["name"] == "Шаблон детальный"

    @pytest.mark.asyncio
    async def test_update_schedule_template_success(
        self,
        service: MerchandiserScheduleService,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест успешного обновления шаблона графика."""
        guid = UUID("a1b2c3d4-e5f6-7890-1234-567890abcdef")
        body = TemplateUpdate(name="Обновлённый шаблон", supplierId="11508")
        mock_client_1c.patch.return_value = {"error": 0, "data": {"guid": str(guid), "name": "Обновлённый шаблон"}}

        result = await service.update_schedule_template(guid=guid, body=body, user=test_user)

        mock_client_1c.patch.assert_called_once()
        assert result["name"] == "Обновлённый шаблон"

    async def test_user_suppliers_validation_success(self, test_user: User) -> None:
        """Тест успешной валидации контрагента у пользователя."""
        from core.api.apps.merchandising.services.v1.employee import MerchandiserServiceImpl

        await MerchandiserServiceImpl.user_suppliers_validation(test_user, "11508")  # не должно вызывать исключение

    async def test_user_suppliers_validation_invalid_supplier(self, test_user: User) -> None:
        """Тест ошибки при недоступном контрагенте."""
        from core.api.apps.merchandising.services.v1.employee import MerchandiserServiceImpl

        with pytest.raises(Exception, match="Указан недоступный контрагент"):
            await MerchandiserServiceImpl.user_suppliers_validation(test_user, "99999")

    async def test_user_suppliers_validation_no_suppliers(self, test_user: User) -> None:
        """Тест ошибки при отсутствии контрагентов у пользователя."""
        from core.api.apps.merchandising.services.v1.employee import MerchandiserServiceImpl

        user = test_user.model_copy(update={"suppliers": [], "customers": []})
        with pytest.raises(Exception, match="У пользователя не выставлены контрагенты"):
            await MerchandiserServiceImpl.user_suppliers_validation(user, "11508")

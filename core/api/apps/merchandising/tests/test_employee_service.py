"""Модульные тесты для MerchandiserServiceImpl."""

from unittest.mock import AsyncMock
from uuid import UUID

import pytest

from core.api.apps.auth.models import User
from core.api.apps.merchandising.exceptions import ExternalServiceException
from core.api.apps.merchandising.schemas.employee.body import MerchandiserCreate, MerchandiserUpdate
from core.api.apps.merchandising.schemas.employee.data import MerchandiserShortData
from core.api.apps.merchandising.services.v1.employee import MerchandiserServiceImpl
from core.srv.services.client_1c.services.client_1c import AbstractClient1c


class TestMerchandiserServiceImpl:
    """Тестовый класс для MerchandiserServiceImpl."""

    @pytest.fixture
    def service(self, mock_client_1c) -> MerchandiserServiceImpl:
        """Создать экземпляр MerchandiserServiceImpl для тестирования."""
        return MerchandiserServiceImpl(_client1c=mock_client_1c, _base_url="/merchandisers")

    @pytest.fixture
    def mock_client_1c(self):
        mock = AsyncMock(spec=AbstractClient1c)
        mock.get = AsyncMock()
        mock.post = AsyncMock()
        mock.patch = AsyncMock()
        return mock

    @pytest.mark.asyncio
    async def test_get_merchandisers_list_success(
        self,
        service: MerchandiserServiceImpl,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест успешного получения списка мерчендайзеров."""
        supplier_id = "11508"
        mock_response = {
            "data": {
                "list": [
                    {
                        "guid": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
                        "fio": "Иванов Иван Иванович",
                        "status": "active",
                        "isActive": True,
                        "notAllRequiredFieldsAreFilledIn": False,
                        "reasonForDeactivation": None,
                        "comment": "",
                    }
                ],
                "size": 1,
            }
        }
        mock_client_1c.get.return_value = mock_response

        result, total = await service.get_merchandisers_list(
            start=0, size=20, filters="", sorts="", user=test_user, supplier_id=supplier_id
        )

        mock_client_1c.get.assert_called_once()
        assert len(result) == 1
        assert isinstance(result[0], MerchandiserShortData)
        assert result[0].fio == "Иванов Иван Иванович"
        assert total == 1

    @pytest.mark.asyncio
    async def test_create_merchandiser_success(
        self,
        service: MerchandiserServiceImpl,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест успешного создания мерчендайзера."""
        body = MerchandiserCreate(
            fio="Петров Петр Петрович",
            supplierId="11508",
        )
        mock_client_1c.post.return_value = {"error": 0, "data": {"guid": "new-guid"}}

        result = await service.create_merchandiser(body=body, user=test_user)

        mock_client_1c.post.assert_called_once()
        assert result == {"guid": "new-guid"}

    @pytest.mark.asyncio
    async def test_create_merchandiser_failure(
        self,
        service: MerchandiserServiceImpl,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест ошибки при создании мерчендайзера."""
        body = MerchandiserCreate(
            fio="Петров Петр Петрович",
            supplierId="11508",
        )
        mock_client_1c.post.return_value = {"error": 1, "messages": ["Ошибка валидации"]}

        with pytest.raises(ExternalServiceException) as exc_info:
            await service.create_merchandiser(body=body, user=test_user)

        assert "Ошибка валидации" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_get_merchandiser_details_success(
        self,
        service: MerchandiserServiceImpl,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест успешного получения данных мерчендайзера."""
        merchandiser_guid = UUID("a1b2c3d4-e5f6-7890-1234-567890abcdef")
        supplier_id = "11508"
        mock_response = {
            "data": {
                "fio": "Сидоров Сидор Сидорович",
                "status": "active",
                "passportSeries": "1234",
                "passportNumber": "567890",
                "inn": "123456789012",
                "dateOfBirth": "1990-01-01",
                "medicalBookNumber": "MB123456",
                "email": "sidorov@example.com",
                "phone": "+79991234567",
                "responsibleName": "Ответственный",
                "responsiblePhone": "+79997654321",
                "responsibleEmail": "resp@example.com",
                "stores": ["store-1", "store-2"],
                "residentialAddress": "г. Москва, ул. Тестовая, д. 1",
                "reasonForDeactivation": None,
            }
        }
        mock_client_1c.get.return_value = mock_response

        result = await service.get_merchandiser_details(
            merchandiser_guid=merchandiser_guid, supplier_id=supplier_id, user=test_user
        )

        mock_client_1c.get.assert_called_once()
        assert isinstance(result, dict)
        assert result["fio"] == "Сидоров Сидор Сидорович"
        assert result["guid"] == merchandiser_guid

    @pytest.mark.asyncio
    async def test_update_merchandiser_success(
        self,
        service: MerchandiserServiceImpl,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест успешного обновления данных мерчендайзера."""
        merchandiser_guid = UUID("a1b2c3d4-e5f6-7890-1234-567890abcdef")
        body = MerchandiserUpdate(
            fio="Новое имя",
            status="inactive",
            reasonForDeactivation="Уволен",
            supplierId="11508",
        )
        mock_response = {
            "data": {
                "fio": "Новое имя",
                "status": "inactive",
                "reasonForDeactivation": "Уволен",
            }
        }
        mock_client_1c.patch.return_value = mock_response

        result = await service.update_merchandiser(merchandiser_guid=merchandiser_guid, body=body, user=test_user)

        mock_client_1c.patch.assert_called_once()
        assert result == mock_response["data"]

    @pytest.mark.asyncio
    async def test_get_merchandiser_photo_success(
        self,
        service: MerchandiserServiceImpl,
        mock_client_1c,
        test_user: User,
    ) -> None:
        """Тест успешного получения фото мерчендайзера."""
        merchandiser_guid = UUID("a1b2c3d4-e5f6-7890-1234-567890abcdef")
        supplier_id = "11508"
        mock_response = {"data": {"photo": "base64encodedstring"}}
        mock_client_1c.get.return_value = mock_response

        result = await service.get_merchandiser_photo(
            merchandiser_guid=merchandiser_guid, supplier_id=supplier_id, user=test_user
        )

        mock_client_1c.get.assert_called_once()
        assert isinstance(result, dict)
        assert result["photo"] == "base64encodedstring"

    async def test_user_suppliers_validation_success(self, test_user: User) -> None:
        """Тест успешной валидации контрагента у пользователя."""
        await MerchandiserServiceImpl.user_suppliers_validation(test_user, "11508")  # не должно вызывать исключение

    async def test_user_suppliers_validation_invalid_supplier(self, test_user: User) -> None:
        """Тест ошибки при недоступном контрагенте."""
        with pytest.raises(Exception, match="Указан недоступный контрагент"):
            await MerchandiserServiceImpl.user_suppliers_validation(test_user, "99999")

    async def test_user_suppliers_validation_no_suppliers(self, test_user: User) -> None:
        """Тест ошибки при отсутствии контрагентов у пользователя."""
        user = test_user.model_copy(update={"suppliers": [], "customers": []})
        with pytest.raises(Exception, match="У пользователя не выставлены контрагенты"):
            await MerchandiserServiceImpl.user_suppliers_validation(user, "11508")

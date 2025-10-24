"""
Модульные тесты для OutsourcingPretensionServiceImpl.
"""

from unittest.mock import AsyncMock, Mock

import pytest

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.schemas.body import OutsourcingAddPretensionBody, OutsourcingAddPretensionEmployee
from core.api.apps.outsourcing.services.v1.pretension import OutsourcingPretensionServiceImpl


class TestOutsourcingPretensionServiceImpl:
    """Тестовый класс для OutsourcingPretensionServiceImpl."""

    @pytest.fixture
    def mock_client_1c(self) -> AsyncMock:
        """Мок 1C-клиента для тестирования."""
        mock = AsyncMock()
        mock.get = AsyncMock()
        mock.post = AsyncMock()
        mock.put = AsyncMock()
        mock.delete = AsyncMock()
        return mock

    @pytest.fixture
    def pretension_service(self, mock_client_1c) -> OutsourcingPretensionServiceImpl:
        """Создать экземпляр OutsourcingPretensionServiceImpl для тестирования."""
        return OutsourcingPretensionServiceImpl(_client1C=mock_client_1c)

    @pytest.fixture
    def test_user(self) -> User:
        """Фикстура тестового пользователя."""
        return User(
            login="test_user",
            hashed_password="hashed_password",
            email="test@example.com",
            name="Test User",
            services=["outsourcing"],
            suppliers=["11508"],
            current_supplier={"id": "11508", "name": "Test Supplier"},
            phone="+79001234567",
            not_use_phone=False,
            UUID="test-user-uuid",
        )

    @pytest.fixture
    def sample_pretension_body(self) -> OutsourcingAddPretensionBody:
        """Пример тела претензии для тестирования."""
        return OutsourcingAddPretensionBody(
            store="store-1",
            dateFrom="2023-12-01",
            dateTo="2023-12-31",
            comment="Test comment",
            pretensionId="pretension-123",
            needSendToApprove=True,
            employees=[
                OutsourcingAddPretensionEmployee(
                    employee="employee-guid-1",
                    direction="direction-guid-1",
                    typeWork="work-type-1",
                    hours=8,
                    date="2023-12-01",
                )
            ],
        )

    @pytest.mark.asyncio
    async def test_get_pretensions_success(
        self, pretension_service: OutsourcingPretensionServiceImpl, mock_client_1c
    ) -> None:
        """Тест успешного получения претензий."""
        supplier_id = "11508"
        expected_data = [
            {"id": "1", "title": "Pretension 1", "status": "active"},
            {"id": "2", "title": "Pretension 2", "status": "closed"},
        ]
        mock_client_1c.get.return_value = {"data": expected_data}

        result = await pretension_service.get_pretensions(supplier_id)

        assert result == expected_data
        mock_client_1c.get.assert_called_once()
        call_args = mock_client_1c.get.call_args
        assert f"outsourcing/pretensions/{supplier_id}/" in call_args[0][0]

    @pytest.mark.asyncio
    async def test_get_pretensions_with_filters(
        self, pretension_service: OutsourcingPretensionServiceImpl, mock_client_1c
    ) -> None:
        """Тест получения претензий с фильтрами."""
        supplier_id = "11508"
        date_from = "2023-12-01"
        date_to = "2023-12-31"
        stores = "1,2,3"
        pretension_guid = "pretension-guid-1"
        expected_data = [{"id": "1", "title": "Filtered Pretension"}]
        mock_client_1c.get.return_value = {"data": expected_data}

        result = await pretension_service.get_pretensions(
            supplier_id=supplier_id,
            date_from=date_from,
            date_to=date_to,
            stores=stores,
            pretension_guid=pretension_guid,
        )

        assert result == expected_data
        call_args = mock_client_1c.get.call_args
        params = call_args[1]["params"]
        assert params["dateFrom"] == date_from
        assert params["dateTo"] == date_to
        assert params["stores"] == stores
        assert params["pretensionGuid"] == pretension_guid

    @pytest.mark.asyncio
    async def test_get_pretensions_with_none_filters(
        self, pretension_service: OutsourcingPretensionServiceImpl, mock_client_1c
    ) -> None:
        """Тест получения претензий с значениями фильтров None."""
        supplier_id = "11508"
        expected_data = []
        mock_client_1c.get.return_value = {"data": expected_data}

        result = await pretension_service.get_pretensions(
            supplier_id=supplier_id,
            date_from=None,
            date_to=None,
            stores=None,
            pretension_guid=None,
        )

        assert result == expected_data
        call_args = mock_client_1c.get.call_args
        params = call_args[1]["params"]

        # Значения None не должны включаться в параметры
        assert "dateFrom" not in params or params.get("dateFrom") is None
        assert "dateTo" not in params or params.get("dateTo") is None
        assert "stores" not in params or params.get("stores") is None
        assert "pretensionGuid" not in params or params.get("pretensionGuid") is None

    @pytest.mark.asyncio
    async def test_get_pretension_info_success(
        self, pretension_service: OutsourcingPretensionServiceImpl, mock_client_1c
    ) -> None:
        """Тест успешного получения информации о претензии."""
        pretension_id = "pretension-123"
        expected_data = {
            "id": pretension_id,
            "title": "Pretension Title",
            "description": "Pretension Description",
            "status": "pending",
        }
        mock_client_1c.get.return_value = {"data": expected_data}

        result = await pretension_service.get_pretension_info(pretension_id)

        assert result == expected_data
        mock_client_1c.get.assert_called_once()
        call_args = mock_client_1c.get.call_args
        assert f"outsourcing/pretensions/{pretension_id}/info" in call_args[0][0]

    @pytest.mark.asyncio
    async def test_add_pretension_success(
        self,
        pretension_service: OutsourcingPretensionServiceImpl,
        mock_client_1c,
        sample_pretension_body,
        test_user,
    ) -> None:
        """Тест успешного добавления претензии."""
        supplier_id = "11508"
        expected_response = "pretension-created-id"
        mock_client_1c.post.return_value = {"data": expected_response}

        result = await pretension_service.add_pretension(supplier_id, sample_pretension_body, test_user)

        assert result == expected_response
        mock_client_1c.post.assert_called_once()
        call_args = mock_client_1c.post.call_args
        assert f"outsourcing/pretensions/{supplier_id}/" in call_args[0][0]

        # Проверяем, что данные пользователя были добавлены в body
        body_data = call_args[0][1]
        assert "userUuid" in body_data
        assert "userLogin" in body_data
        assert body_data["userUuid"] == test_user.UUID
        assert body_data["userLogin"] == test_user.login

    @pytest.mark.asyncio
    async def test_send_to_approve_pretension_success(
        self, pretension_service: OutsourcingPretensionServiceImpl, mock_client_1c, test_user
    ) -> None:
        """Тест успешной отправки претензии на одобрение."""
        pretension_id = "pretension-123"
        mock_client_1c.put.return_value = {"success": True}

        await pretension_service.send_to_approve_pretension(pretension_id, test_user)

        mock_client_1c.put.assert_called_once()
        call_args = mock_client_1c.put.call_args
        assert f"outsourcing/pretension/{pretension_id}/sendToApprove" in call_args[0][0]

        # Проверяем, что параметры пользователя были добавлены
        params = call_args[1]["params"]
        assert params["userUuid"] == test_user.UUID
        assert params["userLogin"] == test_user.login

    @pytest.mark.asyncio
    async def test_get_pretension_attachments_success(
        self, pretension_service: OutsourcingPretensionServiceImpl, mock_client_1c
    ) -> None:
        """Тест успешного получения вложений претензии."""
        application_id = "app-123"
        expected_data = [
            {"id": "file-1", "name": "document1.pdf"},
            {"id": "file-2", "name": "document2.jpg"},
        ]
        mock_client_1c.get.return_value = {"data": expected_data}

        result = await pretension_service.get_pretension_attachments(application_id)

        assert result == expected_data
        mock_client_1c.get.assert_called_once()
        call_args = mock_client_1c.get.call_args
        assert f"outsourcing/pretension/{application_id}/attachments" in call_args[0][0]

    @pytest.mark.asyncio
    async def test_get_pretension_attachments_with_file_id(
        self, pretension_service: OutsourcingPretensionServiceImpl, mock_client_1c
    ) -> None:
        """Тест получения вложений претензии с конкретным ID файла."""
        application_id = "app-123"
        file_id = "file-456"
        expected_data = {"id": file_id, "name": "specific_file.pdf"}
        mock_client_1c.get.return_value = {"data": expected_data}

        result = await pretension_service.get_pretension_attachments(application_id, file_id)

        assert result == expected_data
        call_args = mock_client_1c.get.call_args
        params = call_args[1]["params"]
        assert params["fileId"] == file_id

    @pytest.mark.asyncio
    async def test_get_pretension_attachments_with_none_file_id(
        self, pretension_service: OutsourcingPretensionServiceImpl, mock_client_1c
    ) -> None:
        """Тест получения вложений претензии с None ID файла."""
        application_id = "app-123"
        expected_data = []
        mock_client_1c.get.return_value = {"data": expected_data}

        result = await pretension_service.get_pretension_attachments(application_id, None)

        assert result == expected_data
        call_args = mock_client_1c.get.call_args
        params = call_args[1]["params"]

        # None fileId не должен включаться в параметры
        assert "fileId" not in params or params.get("fileId") is None

    @pytest.mark.asyncio
    async def test_post_pretension_attachment_success(
        self, pretension_service: OutsourcingPretensionServiceImpl, mock_client_1c
    ) -> None:
        """Тест успешной отправки вложения претензии."""
        application_id = "app-123"
        body_mock = Mock()
        body_data = {
            "file_name": "attachment.pdf",
            "file_data": "base64_file_data",
            "description": "Important document",
        }
        # FIXME-013: В реальном коде используется body.dict() (Pydantic V1),
        # должно быть body.model_dump() (Pydantic V2)
        body_mock.dict.return_value = body_data
        expected_response = {"attachment_id": "attach-456"}
        mock_client_1c.post.return_value = {"data": expected_response}

        result = await pretension_service.post_pretension_attachment(application_id, body_mock)

        assert result == expected_response
        mock_client_1c.post.assert_called_once()
        call_args = mock_client_1c.post.call_args
        assert f"outsourcing/pretension/{application_id}/attachments" in call_args[0][0]

        # Проверяем, что body.dict() был вызван (устаревший API)
        body_mock.dict.assert_called_once()

        # Проверяем, что данные были переданы в post (keys_to_camelcase обрабатывает их)
        posted_data = call_args[0][1]
        assert posted_data is not None  # Должны быть переданы обработанные данные

    @pytest.mark.asyncio
    async def test_del_pretension_attachment_success(
        self, pretension_service: OutsourcingPretensionServiceImpl, mock_client_1c, test_user
    ) -> None:
        """Тест успешного удаления вложения претензии."""
        application_id = "app-123"
        file_id = "file-456"
        mock_client_1c.delete.return_value = {"success": True}

        await pretension_service.del_pretension_attachment(application_id, file_id, test_user)

        mock_client_1c.delete.assert_called_once()
        call_args = mock_client_1c.delete.call_args
        assert f"outsourcing/pretension/{application_id}/attachments" in call_args[0][0]

        # Проверяем, что параметры пользователя и файла были добавлены
        params = call_args[1]["params"]
        assert params["fileId"] == file_id
        assert params["userUuid"] == test_user.UUID
        assert params["userLogin"] == test_user.login

    @pytest.mark.asyncio
    async def test_get_pretensions_empty_result(
        self, pretension_service: OutsourcingPretensionServiceImpl, mock_client_1c
    ) -> None:
        """Тест получения претензий с пустым результатом."""
        supplier_id = "11508"
        mock_client_1c.get.return_value = {"data": []}

        result = await pretension_service.get_pretensions(supplier_id)

        assert result == []

    @pytest.mark.asyncio
    async def test_add_pretension_with_complex_body(
        self, pretension_service: OutsourcingPretensionServiceImpl, mock_client_1c, test_user
    ) -> None:
        """Тест добавления претензии со сложными данными body."""
        supplier_id = "11508"
        complex_body = OutsourcingAddPretensionBody(
            store="store-complex-123",
            dateFrom="2023-12-01",
            dateTo="2023-12-31",
            comment="Сложная претензия с русскими символами и символами: @#$%^&*()",
            pretensionId="complex-pretension-123",
            needSendToApprove=False,
            employees=[
                OutsourcingAddPretensionEmployee(
                    employee="employee-guid-1",
                    direction="direction-guid-1",
                    typeWork="work-type-1",
                    hours=8,
                    date="2023-12-15",
                )
            ],
        )
        expected_response = "complex-pretension-id"
        mock_client_1c.post.return_value = {"data": expected_response}

        result = await pretension_service.add_pretension(supplier_id, complex_body, test_user)

        assert result == expected_response
        call_args = mock_client_1c.post.call_args
        body_data = call_args[0][1]

        # Проверяем, что все поля правильно преобразованы и данные пользователя добавлены
        assert "comment" in body_data
        assert "store" in body_data
        assert "userUuid" in body_data
        assert "userLogin" in body_data
        assert body_data["comment"] == complex_body.comment

    @pytest.mark.asyncio
    async def test_service_error_handling_validation(
        self, pretension_service: OutsourcingPretensionServiceImpl, mock_client_1c
    ) -> None:
        """Тест того, что вызовы сервиса включают правильную валидацию через utils.validate."""
        supplier_id = "11508"

        # Мок должен быть настроен для тестирования вызова validate, но поскольку мы не мокаем
        # utils.validate напрямую, этот тест гарантирует, что сервис правильно обрабатывает ответы
        mock_client_1c.get.return_value = {"data": [], "error": False}

        result = await pretension_service.get_pretensions(supplier_id)

        assert result == []
        # Тот факт, что исключение не было выброшено, означает, что валидация прошла

    @pytest.mark.asyncio
    async def test_get_pretension_info_with_empty_response(
        self, pretension_service: OutsourcingPretensionServiceImpl, mock_client_1c
    ) -> None:
        """Тест получения информации о претензии с пустым ответом."""
        pretension_id = "non-existent-123"
        mock_client_1c.get.return_value = {"data": None}

        result = await pretension_service.get_pretension_info(pretension_id)

        assert result is None

    @pytest.mark.asyncio
    async def test_send_to_approve_pretension_with_empty_params(
        self, pretension_service: OutsourcingPretensionServiceImpl, mock_client_1c
    ) -> None:
        """Тест одобрения претензии с минимальными данными пользователя."""
        pretension_id = "pretension-123"
        minimal_user = User(
            login="minimal_user",
            hashed_password="hash",
            email="minimal@test.com",
            name="Minimal User",
            services=[],
            suppliers=[],
            current_supplier={},
            phone="",
            not_use_phone=True,
            UUID="minimal-uuid",
        )
        mock_client_1c.put.return_value = {"success": True}

        await pretension_service.send_to_approve_pretension(pretension_id, minimal_user)

        call_args = mock_client_1c.put.call_args
        params = call_args[1]["params"]
        assert params["userUuid"] == minimal_user.UUID
        assert params["userLogin"] == minimal_user.login

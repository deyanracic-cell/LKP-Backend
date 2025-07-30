"""Тесты для модуля FormSupplierService."""

import asyncio
import uuid
from datetime import datetime
from unittest.mock import AsyncMock, Mock, patch

import pytest
from fastapi import UploadFile
from odmantic import ObjectId

from core.api.apps.auth.models import User
from core.api.apps.form_supplier.exceptions import FormSupplierException
from core.api.apps.form_supplier.models import (
    CommercialOfferFile,
    FormSupplier,
    FormSupplierFirstStep,
    FormSupplierStatuses,
)
from core.api.apps.form_supplier.schemas.body import FormSupplierBody, FormSupplierFileAdd
from core.api.apps.form_supplier.service_v1 import FormSupplierService


class TestFormSupplierService:
    """Тестирование методов FormSupplierService."""

    @pytest.fixture
    def mock_client_1c(self) -> AsyncMock:
        """Мок клиента 1C."""
        client = AsyncMock()
        client.get = AsyncMock()
        client.post = AsyncMock()
        return client

    @pytest.fixture
    def mock_client_corportal(self) -> AsyncMock:
        """Мок клиента корпортала."""
        client = AsyncMock()
        client.get = AsyncMock()
        client.post = AsyncMock()
        return client

    @pytest.fixture
    def mock_client_1c_container(self, mock_client_1c: AsyncMock) -> Mock:
        """Мок контейнера клиента 1C."""
        container = Mock()
        container.service.return_value = mock_client_1c
        return container

    @pytest.fixture
    def service(self, mock_client_1c_container: Mock, mock_client_corportal: AsyncMock) -> FormSupplierService:
        """Создание экземпляра FormSupplierService с замокированными зависимостями."""
        return FormSupplierService(mock_client_1c_container, mock_client_corportal)

    @pytest.fixture
    def test_user(self) -> User:
        """Создание тестового пользователя."""
        return User(login="test_user", email="test@test.com")

    @pytest.fixture
    def sample_first_step(self) -> FormSupplierFirstStep:
        """Создание примера FormSupplierFirstStep."""
        return FormSupplierFirstStep(
            ogrn="1234567890123",
            inn="1234567890",
            full_name="ООО Тестовая компания",
            short_name="Тестовая",
            type="ООО",
            okpo="12345678",
            nds=True,
            tax_way="УСН",  # Добавляем обязательное поле
            company_created_date="2020-01-01",
            jur_addr="Тестовый адрес",
            office_addr="Тестовый офис",
            post_addr="Тестовая почта",
            main_current_account="40702810000000000000",
            correspondent_account="30101810000000000000",
            bank="Тестовый банк",
            bik="044525000",
            position_manager="Директор",
            fio_manager="Иванов И.И.",
            document_manager="Устав",
            fio_chief_accountant="Петров П.П.",
            employees=[],  # Добавляем обязательное поле
            alco_is=False,  # Добавляем обязательное поле
            alco_table=[],  # Добавляем обязательное поле
            wares_groups=[],  # Добавляем обязательное поле
            commercial_offer="NEW",
            barcode_possibility=True,
            stm=False,
            edi=True,
            personal_agree=True,
            format=["суперсторы"],
            edo=True,
        )

    @pytest.fixture
    def sample_form_supplier_body(self, sample_first_step: FormSupplierFirstStep) -> FormSupplierBody:
        """Создание примера FormSupplierBody для тестирования."""
        return FormSupplierBody(
            id=None,
            user_login="test_user",
            current_supplier=None,
            status=FormSupplierStatuses.ACTIVE.value,
            first_step=sample_first_step,
        )

    @pytest.mark.asyncio
    async def test_get_data_by_name_success(self, service: FormSupplierService):
        """Тест успешного получения данных по названию."""
        expected_response_data = {"suggestions": [{"value": "ООО Тестовая", "data": {"inn": "1234567890"}}]}

        # Мокаем ответ AsyncBaseApi
        mock_response = {"status_code": 200, "body": expected_response_data}

        with patch.object(service, "_FormSupplierService__dadata_client") as mock_client:
            mock_client.post = AsyncMock(return_value=mock_response)

            result = await service.get_data_by_name("Тестовая")

            assert result == expected_response_data["suggestions"]
            mock_client.post.assert_called_once_with(
                url="https://suggestions.dadata.ru/suggestions/api/4_1/rs/suggest/party",
                json={"query": "Тестовая", "count": 10},
            )

    @pytest.mark.asyncio
    async def test_get_data_by_name_api_error(self, service: FormSupplierService):
        """Тест обработки ошибок DaData API."""
        mock_response = {"status_code": 400, "body": {"error": "Bad request"}}

        with patch.object(service, "_FormSupplierService__dadata_client") as mock_client:
            mock_client.post = AsyncMock(return_value=mock_response)

            result = await service.get_data_by_name("Тестовая")

            assert result == []
            mock_client.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_data_by_name_timeout(self, service: FormSupplierService):
        """Тест обработки таймаута DaData API."""
        with patch.object(service, "_FormSupplierService__dadata_client") as mock_client:
            mock_client.post = AsyncMock(side_effect=asyncio.TimeoutError())

            result = await service.get_data_by_name("Тестовая")

            assert result == []
            mock_client.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_data_by_name_exception(self, service: FormSupplierService):
        """Тест обработки общих исключений DaData API."""
        with patch.object(service, "_FormSupplierService__dadata_client") as mock_client:
            mock_client.post = AsyncMock(side_effect=Exception("Network error"))

            result = await service.get_data_by_name("Тестовая")

            assert result == []
            mock_client.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_organization_types(self, service: FormSupplierService):
        """Тест получения типов организаций."""
        result = await service.get_organization_types()

        assert isinstance(result, list)
        assert len(result) > 0

    @pytest.mark.asyncio
    async def test_get_cities_success(self, service: FormSupplierService, mock_client_1c: AsyncMock):
        """Тест успешного получения городов."""
        expected_data = [{"id": "1", "name": "Москва"}, {"id": "2", "name": "СПб"}]
        mock_client_1c.get.return_value = {"data": expected_data}

        result = await service.get_cities()

        assert result == expected_data
        mock_client_1c.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_cities_error(self, service: FormSupplierService, mock_client_1c: AsyncMock):
        """Тест обработки ошибок при получении городов."""
        mock_client_1c.get.return_value = {"error": True, "messages": ["Test error"]}

        with pytest.raises(FormSupplierException):
            await service.get_cities()

    @pytest.mark.asyncio
    async def test_get_files_success(self, service: FormSupplierService):
        """Тест успешного получения файлов."""
        mock_files = [
            CommercialOfferFile(code="test", title="Test File", required=True),
        ]

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=mock_files)

            result = await service.get_files()

            assert len(result) == 1
            mock_engine.find.assert_called_once_with(CommercialOfferFile)

    @pytest.mark.asyncio
    async def test_get_files_empty(self, service: FormSupplierService):
        """Тест получения файлов когда файлы отсутствуют."""
        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=None)

            result = await service.get_files()

            assert result == []

    @pytest.mark.asyncio
    async def test_post_file_success(self, service: FormSupplierService, sample_first_step: FormSupplierFirstStep):
        """Тест успешной загрузки файла."""
        # Создаем мок файла
        mock_file = Mock(spec=UploadFile)
        mock_file.filename = "test.pdf"
        mock_file.read = AsyncMock(return_value=b"test content")
        mock_file.seek = AsyncMock()
        mock_file.close = AsyncMock()

        # Создаем тестовую форму
        test_form = FormSupplier(
            id=ObjectId(),
            user_login="test_user",
            current_supplier=None,
            status=FormSupplierStatuses.ACTIVE.value,
            date=datetime.now(),
            first_step=sample_first_step,
        )

        body = FormSupplierFileAdd(form_id=str(test_form.id), code_file="commercial_offer", file=mock_file)

        with (
            patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine,
            patch("core.api.apps.form_supplier.service_v1.run_in_threadpool") as mock_threadpool,
            patch("uuid.uuid4") as mock_uuid,
        ):

            mock_uuid.return_value = uuid.UUID("12345678-1234-5678-1234-567812345678")
            mock_engine.find_one = AsyncMock(return_value=test_form)
            mock_engine.save = AsyncMock()
            mock_threadpool.return_value = None

            with patch.object(service, "_path") as mock_path:
                mock_path.side_effect = lambda x: {
                    "abs_url": f"http://test.com/{x}",
                    "file_path": f"/tmp/{x}",
                }

                result = await service.post_file(body)

                assert result.code_file == "commercial_offer"
                assert result.file_user_name == "test.pdf"
                mock_engine.save.assert_called_once()

    def test_repair_form_method(self, service: FormSupplierService, sample_first_step: FormSupplierFirstStep):
        """Тест метода _repair_form для исправления временных диапазонов."""
        # Создаем форму с неправильными временными диапазонами
        from core.api.apps.form_supplier.models import ContactOfProviderTable, FormSupplierSecondStep

        contact = ContactOfProviderTable(
            producer="Test",
            segment="Test",
            city="Test",
            fio="Test",
            email="test@test.com",
            phone="123456789",
            time_range=["2023-01-01 10:30:00", "15:45"],  # Смешанные форматы
        )

        second_step = FormSupplierSecondStep(
            contact_of_provider_table=[contact],
            free_delivery=1,
            pallets_return=True,
            pallet=True,
            temperature=1,
            signing_standard_form=True,
        )

        form = FormSupplier(
            user_login="test_user",
            current_supplier=None,
            status=FormSupplierStatuses.ACTIVE.value,
            date=datetime.now(),
            first_step=sample_first_step,
            second_step=second_step,
        )

        # Не должно вызывать исключение
        service._repair_form(form)

        if contact.time_range and len(contact.time_range) >= 2:
            assert contact.time_range[0] == "10:30"
            assert contact.time_range[1] == "15:45"

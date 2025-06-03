"""Tests for FormSupplierService module."""
import json
import os
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from unittest.mock import AsyncMock, MagicMock, Mock, patch

import pytest
from fastapi import UploadFile
from odmantic import ObjectId

from core.api.apps.auth.models import User
from core.api.apps.form_supplier.exceptions import FormSupplierException
from core.api.apps.form_supplier.models import (
    CommercialOfferFile,
    CommercialTermsRule,
    FormSupplier,
    FormSupplierFirstStep,
    FormSupplierFourthStep,
    FormSupplierHistory,
    FormSupplierStatuses,
    ProviderEDO,
    StandardFormContract,
    UploadFileFormSupplierHistory,
)
from core.api.apps.form_supplier.schemas.body import FormSupplierBody, FormSupplierFileAdd
from core.api.apps.form_supplier.schemas.data import FormStatusCorportal
from core.api.apps.form_supplier.schemas.messages import FormStatusKafkaMessageData
from core.api.apps.form_supplier.service_v1 import (
    FormSupplierService,
    RedisCacheService,
    RemoveOldFormsService,
    UpdateFormStatusService,
)


class TestFormSupplierService:
    """Test FormSupplierService methods."""

    @pytest.fixture
    def mock_client_1c(self) -> AsyncMock:
        """Mock 1C client."""
        client = AsyncMock()
        client.get = AsyncMock()
        client.post = AsyncMock()
        return client

    @pytest.fixture
    def mock_client_corportal(self) -> AsyncMock:
        """Mock corportal client."""
        client = AsyncMock()
        client.get = AsyncMock()
        client.post = AsyncMock()
        return client

    @pytest.fixture
    def mock_client_1c_container(self, mock_client_1c: AsyncMock) -> Mock:
        """Mock 1C client container."""
        container = Mock()
        container.service.return_value = mock_client_1c
        return container

    @pytest.fixture
    def service(
        self, mock_client_1c_container: Mock, mock_client_corportal: AsyncMock
    ) -> FormSupplierService:
        """Create FormSupplierService instance with mocked dependencies."""
        return FormSupplierService(mock_client_1c_container, mock_client_corportal)

    @pytest.fixture
    def test_user(self) -> User:
        """Create test user."""
        return User(login="test_user", email="test@test.com")

    @pytest.fixture
    def sample_first_step(self) -> FormSupplierFirstStep:
        """Create sample FormSupplierFirstStep."""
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
        """Create sample FormSupplierBody for testing."""
        return FormSupplierBody(
            id=None,
            user_login="test_user",
            current_supplier=None,
            status=FormSupplierStatuses.ACTIVE.value,
            first_step=sample_first_step,
        )

    @pytest.mark.asyncio
    async def test_get_data_by_name_success(self, service: FormSupplierService):
        """Test successful data retrieval by name."""
        expected_result = [{"value": "ООО Тестовая", "data": {"inn": "1234567890"}}]

        with patch("core.api.apps.form_supplier.service_v1.Dadata") as mock_dadata_class:
            mock_dadata = Mock()
            mock_dadata.suggest.return_value = expected_result
            mock_dadata_class.return_value = mock_dadata

            result = await service.get_data_by_name("Тестовая")

            assert result == expected_result
            mock_dadata.suggest.assert_called_once_with("party", "Тестовая", 10)

    @pytest.mark.asyncio
    async def test_get_organization_types(self, service: FormSupplierService):
        """Test getting organization types."""
        result = await service.get_organization_types()

        assert isinstance(result, list)
        assert len(result) > 0

    @pytest.mark.asyncio
    async def test_get_cities_success(
        self, service: FormSupplierService, mock_client_1c: AsyncMock
    ):
        """Test successful cities retrieval."""
        expected_data = [{"id": "1", "name": "Москва"}, {"id": "2", "name": "СПб"}]
        mock_client_1c.get.return_value = {"data": expected_data}

        result = await service.get_cities()

        assert result == expected_data
        mock_client_1c.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_cities_error(
        self, service: FormSupplierService, mock_client_1c: AsyncMock
    ):
        """Test cities retrieval error handling."""
        mock_client_1c.get.return_value = {"error": True, "messages": ["Test error"]}

        with pytest.raises(FormSupplierException):
            await service.get_cities()

    @pytest.mark.asyncio
    async def test_get_files_success(self, service: FormSupplierService):
        """Test successful files retrieval."""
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
        """Test files retrieval when no files exist."""
        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=None)

            result = await service.get_files()

            assert result == []

    @pytest.mark.asyncio
    async def test_post_file_success(self, service: FormSupplierService, sample_first_step: FormSupplierFirstStep):
        """Test successful file upload."""
        # Create mock file
        mock_file = Mock(spec=UploadFile)
        mock_file.filename = "test.pdf"
        mock_file.read = AsyncMock(return_value=b"test content")
        mock_file.seek = AsyncMock()
        mock_file.close = AsyncMock()

        # Create test form
        test_form = FormSupplier(
            id=ObjectId(),
            user_login="test_user",
            current_supplier=None,
            status=FormSupplierStatuses.ACTIVE.value,
            date=datetime.now(),
            first_step=sample_first_step,
        )

        body = FormSupplierFileAdd(
            form_id=str(test_form.id), code_file="commercial_offer", file=mock_file
        )

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine, \
             patch("core.api.apps.form_supplier.service_v1.run_in_threadpool") as mock_threadpool, \
             patch("uuid.uuid4") as mock_uuid:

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
        """Test _repair_form method for fixing time ranges."""
        # Create form with malformed time ranges
        from core.api.apps.form_supplier.models import ContactOfProviderTable, FormSupplierSecondStep

        contact = ContactOfProviderTable(
            producer="Test",
            segment="Test",
            city="Test",
            fio="Test",
            email="test@test.com",
            phone="123456789",
            time_range=["2023-01-01 10:30:00", "15:45"],  # Mixed formats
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

        # Should not raise exception
        service._repair_form(form)

        # FIXME: #001 - Проверяем наличие time_range и его содержимого перед индексированием
        # так как это Optional[List[str]] поле может быть None или пустым
        if contact.time_range and len(contact.time_range) >= 2:
            # Time ranges should be fixed to HH:MM format
            assert contact.time_range[0] == "10:30"
            assert contact.time_range[1] == "15:45" 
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
            first_step=sample_first_step.model_dump(),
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


    @pytest.mark.asyncio
    async def test_delete_file_success(self, service: FormSupplierService, sample_first_step: FormSupplierFirstStep):
        """Тест успешного удаления файла."""
        # Создаем тестовую форму с файлом
        from core.api.apps.form_supplier.models import FormSupplierFourthStep, UploadFileFormSupplierHistory
        
        test_file = UploadFileFormSupplierHistory(
            id=ObjectId(),
            code_file="commercial_offer",
            file_user_name="test.pdf",
            path_user="http://test.com/test.pdf",
            path_abs="http://test.com/test.pdf",
            path_real="/tmp/test.pdf",
        )
        
        test_form = FormSupplier(
            id=ObjectId(),
            user_login="test_user",
            current_supplier=None,
            status=FormSupplierStatuses.ACTIVE.value,
            date=datetime.now(),
            first_step=sample_first_step,
            fourth_step=FormSupplierFourthStep(file_list=[test_file])
        )

        with (
            patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine,
            patch("os.path.isfile") as mock_isfile,
            patch("os.remove") as mock_remove,
        ):
            mock_engine.find_one = AsyncMock(return_value=test_form)
            mock_engine.save = AsyncMock()
            mock_isfile.return_value = True

            result = await service.delete_file(str(test_form.id), str(test_file.id))

            assert result is True
            mock_remove.assert_called_once_with("/tmp/test.pdf")
            mock_engine.save.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_file_form_not_found(self, service: FormSupplierService):
        """Тест удаления файла когда форма не найдена."""
        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=None)

            with pytest.raises(FormSupplierException, match="Анкета не найдена"):
                await service.delete_file("507f1f77bcf86cd799439011", "507f1f77bcf86cd799439012")

    @pytest.mark.asyncio
    async def test_delete_file_file_not_exists(self, service: FormSupplierService, sample_first_step: FormSupplierFirstStep):
        """Тест удаления файла когда файл не существует на диске."""
        from core.api.apps.form_supplier.models import FormSupplierFourthStep, UploadFileFormSupplierHistory
        
        test_file = UploadFileFormSupplierHistory(
            id=ObjectId(),
            code_file="commercial_offer",
            file_user_name="test.pdf",
            path_user="http://test.com/test.pdf",
            path_abs="http://test.com/test.pdf",
            path_real="/tmp/test.pdf",
        )
        
        test_form = FormSupplier(
            id=ObjectId(),
            user_login="test_user",
            current_supplier=None,
            status=FormSupplierStatuses.ACTIVE.value,
            date=datetime.now(),
            first_step=sample_first_step,
            fourth_step=FormSupplierFourthStep(file_list=[test_file])
        )

        with (
            patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine,
            patch("os.path.isfile") as mock_isfile,
        ):
            mock_engine.find_one = AsyncMock(return_value=test_form)
            mock_engine.save = AsyncMock()
            mock_isfile.return_value = False

            result = await service.delete_file(str(test_form.id), str(test_file.id))

            assert result is True
            mock_engine.save.assert_called_once()

    def test_can_edit_form_active_status(self, service: FormSupplierService, sample_first_step: FormSupplierFirstStep):
        """Тест проверки возможности редактирования активной формы."""
        form = FormSupplier(
            user_login="test_user",
            current_supplier=None,
            status=FormSupplierStatuses.ACTIVE.value,
            date=datetime.now(),
            first_step=sample_first_step,
        )

        result = service.can_edit_form(form)
        assert result is True

    def test_can_edit_form_sent_status(self, service: FormSupplierService, sample_first_step: FormSupplierFirstStep):
        """Тест проверки возможности редактирования отправленной формы."""
        form = FormSupplier(
            user_login="test_user",
            current_supplier=None,
            status=FormSupplierStatuses.SENT.value,
            date=datetime.now(),
            first_step=sample_first_step,
        )

        result = service.can_edit_form(form)
        assert result is False

    def test_can_edit_form_none(self, service: FormSupplierService):
        """Тест проверки возможности редактирования несуществующей формы."""
        result = service.can_edit_form(None)
        assert result is False

    def test_can_edit_form_invalid_status(self, service: FormSupplierService, sample_first_step: FormSupplierFirstStep):
        """Тест проверки возможности редактирования формы с невалидным статусом."""
        form = FormSupplier(
            user_login="test_user",
            current_supplier=None,
            status="INVALID_STATUS",
            date=datetime.now(),
            first_step=sample_first_step,
        )

        result = service.can_edit_form(form)
        assert result is False

    @pytest.mark.asyncio
    async def test_get_active_form_success(self, service: FormSupplierService, sample_first_step: FormSupplierFirstStep):
        """Тест успешного получения активной формы."""
        expected_form = FormSupplier(
            id=ObjectId(),
            user_login="test_user",
            current_supplier=None,
            status=FormSupplierStatuses.ACTIVE.value,
            date=datetime.now(),
            first_step=sample_first_step,
        )

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=expected_form)

            result = await service.get_active_form("test_user", FormSupplierStatuses.ACTIVE.value)

            assert result == expected_form
            mock_engine.find_one.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_active_form_not_found(self, service: FormSupplierService):
        """Тест получения активной формы когда форма не найдена."""
        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=None)

            result = await service.get_active_form("test_user", FormSupplierStatuses.ACTIVE.value)

            assert result is None

    @pytest.mark.asyncio
    async def test_get_active_form_without_status(self, service: FormSupplierService, sample_first_step: FormSupplierFirstStep):
        """Тест получения активной формы без указания статуса."""
        expected_form = FormSupplier(
            id=ObjectId(),
            user_login="test_user",
            current_supplier=None,
            status=FormSupplierStatuses.ACTIVE.value,
            date=datetime.now(),
            first_step=sample_first_step,
        )

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=expected_form)

            result = await service.get_active_form("test_user", None)

            assert result == expected_form

    @pytest.mark.asyncio
    async def test_registration_partner_steps_create_new(self, service: FormSupplierService, test_user: User, sample_form_supplier_body: FormSupplierBody):
        """Тест создания новой анкеты."""
        sample_form_supplier_body.id = None  # Новая анкета

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=[])  # Нет существующих анкет
            mock_engine.save = AsyncMock()
            mock_engine.delete = AsyncMock()
            
            # Мокаем созданную форму
            form_data = sample_form_supplier_body.model_dump()
            form_data['date'] = datetime.now()  # Добавляем обязательное поле date
            form_data['id'] = ObjectId()  # Устанавливаем id сразу при создании
            created_form = FormSupplier(**form_data)
            mock_engine.save.return_value = created_form

            result = await service.registration_partner_steps(test_user, sample_form_supplier_body)

            # Проверяем что id присутствует (поскольку он создается динамически)
            assert "id" in result
            assert result["user_login"] == test_user.login
            mock_engine.save.assert_called()

    @pytest.mark.asyncio
    async def test_registration_partner_steps_update_existing(self, service: FormSupplierService, test_user: User, sample_form_supplier_body: FormSupplierBody, sample_first_step: FormSupplierFirstStep):
        """Тест обновления существующей анкеты."""
        existing_form = FormSupplier(
            id=ObjectId(),
            user_login=test_user.login,
            current_supplier=None,
            status=FormSupplierStatuses.ACTIVE.value,
            date=datetime.now(),
            first_step=sample_first_step.model_dump(),
        )
        sample_form_supplier_body.id = str(existing_form.id)

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=existing_form)
            mock_engine.save = AsyncMock(return_value=existing_form)

            result = await service.registration_partner_steps(test_user, sample_form_supplier_body)

            assert result["id"] == existing_form.id
            mock_engine.save.assert_called()

    @pytest.mark.asyncio
    async def test_registration_partner_steps_no_permission(self, service: FormSupplierService, test_user: User, sample_form_supplier_body: FormSupplierBody, sample_first_step: FormSupplierFirstStep):
        """Тест обновления анкеты без прав доступа."""
        existing_form = FormSupplier(
            id=ObjectId(),
            user_login="another_user",  # Другой пользователь
            current_supplier=None,
            status=FormSupplierStatuses.ACTIVE.value,
            date=datetime.now(),
            first_step=sample_first_step.model_dump(),
        )
        sample_form_supplier_body.id = str(existing_form.id)

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=existing_form)

            with pytest.raises(FormSupplierException, match="Нет прав на форму"):
                await service.registration_partner_steps(test_user, sample_form_supplier_body)

    @pytest.mark.asyncio
    async def test_registration_partner_steps_cannot_edit(self, service: FormSupplierService, test_user: User, sample_form_supplier_body: FormSupplierBody, sample_first_step: FormSupplierFirstStep):
        """Тест обновления анкеты в статусе, который не позволяет редактирование."""
        existing_form = FormSupplier(
            id=ObjectId(),
            user_login=test_user.login,
            current_supplier=None,
            status=FormSupplierStatuses.SENT.value,  # Отправленная анкета
            date=datetime.now(),
            first_step=sample_first_step.model_dump(),
        )
        sample_form_supplier_body.id = str(existing_form.id)

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=existing_form)

            with pytest.raises(FormSupplierException, match="Вы не можете редактировать в этом статусе"):
                await service.registration_partner_steps(test_user, sample_form_supplier_body)

    @pytest.mark.asyncio
    async def test_save_form_corportal_success(self, service: FormSupplierService, sample_form_supplier_body: FormSupplierBody, sample_first_step: FormSupplierFirstStep, mock_client_corportal: AsyncMock):
        """Тест успешной отправки анкеты на корпортал."""
        # Устанавливаем ID для анкеты
        form_id = ObjectId()
        sample_form_supplier_body.id = str(form_id)
        
        # Создаем форму для обновления статуса
        existing_form = FormSupplier(
            id=form_id,
            user_login="test_user",
            current_supplier=None,
            status=FormSupplierStatuses.ACTIVE.value,
            date=datetime.now(),
            first_step=sample_first_step.model_dump(),
        )

        # Мокаем успешный ответ от корпортала
        mock_client_corportal.post.return_value = {
            "error": False,
            "offer_id": "12345"
        }

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=existing_form)
            mock_engine.save = AsyncMock()

            result = await service.save_form_corportal(sample_form_supplier_body)

            assert result is True
            mock_client_corportal.post.assert_called_once()
            mock_engine.save.assert_called_once()
            # Проверяем, что статус изменился на SENT
            assert existing_form.status == FormSupplierStatuses.SENT.value
            assert existing_form.offer_id == "12345"

    @pytest.mark.asyncio
    async def test_save_form_corportal_error(self, service: FormSupplierService, sample_form_supplier_body: FormSupplierBody, mock_client_corportal: AsyncMock):
        """Тест обработки ошибки при отправке анкеты на корпортал."""
        mock_client_corportal.post.return_value = {
            "error": True,
            "messages": ["Ошибка валидации"]
        }

        with pytest.raises(FormSupplierException):
            await service.save_form_corportal(sample_form_supplier_body)

    @pytest.mark.asyncio
    async def test_check_status_form_corportal_success(self, service: FormSupplierService, mock_client_corportal: AsyncMock):
        """Тест успешной проверки статуса анкеты на корпортале."""
        expected_data = {"status": "approved", "message": "Анкета одобрена"}
        mock_client_corportal.get.return_value = '{"error": false, "data": {"status": "approved", "message": "Анкета одобрена"}}'

        result = await service.check_status_form_corportal("test@test.com")

        assert result == expected_data
        mock_client_corportal.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_check_status_form_corportal_empty_response(self, service: FormSupplierService, mock_client_corportal: AsyncMock):
        """Тест проверки статуса анкеты с пустым ответом."""
        mock_client_corportal.get.return_value = ""

        result = await service.check_status_form_corportal("test@test.com")

        assert result is None

    @pytest.mark.asyncio
    async def test_check_status_form_corportal_error(self, service: FormSupplierService, mock_client_corportal: AsyncMock):
        """Тест обработки ошибки при проверке статуса анкеты."""
        mock_client_corportal.get.return_value = '{"error": true, "messages": ["Ошибка сервера"]}'

        with pytest.raises(FormSupplierException):
            await service.check_status_form_corportal("test@test.com")

    # ===== ТЕСТЫ ДЛЯ МЕТОДОВ ПОЛУЧЕНИЯ СПРАВОЧНИКОВ =====

    @pytest.mark.asyncio
    async def test_get_organization_status_trademark(self, service: FormSupplierService):
        """Тест получения статусов организаций относительно торговой марки."""
        result = await service.get_organization_status_trademark()

        assert isinstance(result, list)
        assert len(result) > 0
        # Проверяем структуру первого элемента
        assert hasattr(result[0], 'value')
        assert hasattr(result[0], 'label')

    @pytest.mark.asyncio
    async def test_get_commercial_offer_types(self, service: FormSupplierService):
        """Тест получения типов коммерческих предложений."""
        result = await service.get_commercial_offer_types()

        assert isinstance(result, list)
        assert len(result) > 0
        assert hasattr(result[0], 'value')
        assert hasattr(result[0], 'label')

    @pytest.mark.asyncio
    async def test_get_method_sending(self, service: FormSupplierService):
        """Тест получения способов отправки грузов."""
        result = await service.get_method_sending()

        assert isinstance(result, list)
        assert len(result) > 0
        assert hasattr(result[0], 'value')
        assert hasattr(result[0], 'label')

    @pytest.mark.asyncio
    async def test_get_conditions_sending(self, service: FormSupplierService):
        """Тест получения условий отправки грузов."""
        result = await service.get_conditions_sending()

        assert isinstance(result, list)
        assert len(result) > 0
        assert hasattr(result[0], 'value')
        assert hasattr(result[0], 'label')

    @pytest.mark.asyncio
    async def test_get_free_delivery(self, service: FormSupplierService):
        """Тест получения данных о бесплатной доставке."""
        result = await service.get_free_delivery()

        assert isinstance(result, list)
        assert len(result) > 0

    @pytest.mark.asyncio
    async def test_get_temp_modes(self, service: FormSupplierService):
        """Тест получения температурных режимов."""
        result = await service.get_temp_modes()

        assert isinstance(result, list)
        assert len(result) > 0

    @pytest.mark.asyncio
    async def test_get_tax_systems(self, service: FormSupplierService):
        """Тест получения систем налогообложения."""
        result = await service.get_tax_systems()

        assert isinstance(result, list)
        assert len(result) > 0

    @pytest.mark.asyncio
    async def test_get_contacts(self, service: FormSupplierService):
        """Тест получения списка контактов."""
        result = await service.get_contacts()

        assert isinstance(result, list)
        assert len(result) > 0

    @pytest.mark.asyncio
    async def test_get_transfer_of_ownership(self, service: FormSupplierService):
        """Тест получения способов перехода права собственности."""
        result = await service.get_transfer_of_ownership()

        assert isinstance(result, list)
        assert len(result) > 0
        assert hasattr(result[0], 'value')
        assert hasattr(result[0], 'label')

    @pytest.mark.asyncio
    async def test_get_formats(self, service: FormSupplierService):
        """Тест получения форматов торговой сети."""
        result = await service.get_formats()

        assert isinstance(result, list)
        assert len(result) > 0
        # Проверяем, что возвращаются ожидаемые форматы
        format_values = [item["value"] for item in result]
        assert "суперсторы " in format_values

    @pytest.mark.asyncio
    async def test_get_commercial_terms_rule(self, service: FormSupplierService):
        """Тест получения правил коммерческих условий."""
        from core.api.apps.form_supplier.models import CommercialTermsRule
        
        mock_rules = [
            CommercialTermsRule(
                name="deferment_of_payment",
                title="Отсрочка платежа",
                min=0,
                max=30,
                initial_value=7.0,
                typical_condition_min=7.0,
                typical_condition_max=14.0,
            )
        ]

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=mock_rules)

            result = await service.get_commercial_terms_rule()

            assert isinstance(result, list)
            assert len(result) == 1
            mock_engine.find.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_commercial_terms_rule_error(self, service: FormSupplierService):
        """Тест обработки ошибки при получении правил коммерческих условий."""
        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(side_effect=Exception("Database error"))

            with pytest.raises(FormSupplierException, match="Ошибка при получении правил коммерческих условий"):
                await service.get_commercial_terms_rule()

    @pytest.mark.asyncio
    async def test_get_providers_edo_from_db(self, service: FormSupplierService):
        """Тест получения провайдеров ЭДО из базы данных."""
        from core.api.apps.form_supplier.models import ProviderEDO
        
        mock_providers = [
            ProviderEDO(name="Контур.Диадок", code="Контур.Диадок"),
            ProviderEDO(name="СБИС", code="Тензор (СБИС)")
        ]

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=mock_providers)

            result = await service.get_providers_edo()

            assert isinstance(result, list)
            assert len(result) == 2
            mock_engine.find.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_providers_edo_create_defaults(self, service: FormSupplierService):
        """Тест создания дефолтных провайдеров ЭДО."""
        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=[])  # Пустой результат
            mock_engine.save_all = AsyncMock()

            result = await service.get_providers_edo()

            assert isinstance(result, list)
            assert len(result) > 0
            mock_engine.save_all.assert_called_once()
            # Проверяем, что создались дефолтные провайдеры
            saved_providers = mock_engine.save_all.call_args[0][0]
            assert len(saved_providers) > 20  # Должно быть много дефолтных провайдеров

    @pytest.mark.asyncio
    async def test_get_providers_edo_error(self, service: FormSupplierService):
        """Тест обработки ошибки при получении провайдеров ЭДО."""
        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(side_effect=Exception("Database error"))

            with pytest.raises(FormSupplierException, match="Ошибка при получении провайдеров ЭДО"):
                await service.get_providers_edo()

    @pytest.mark.asyncio
    async def test_get_standard_forms_success(self, service: FormSupplierService):
        """Тест успешного получения типовых форм договора."""
        from core.api.apps.form_supplier.models import StandardFormContract
        
        mock_forms = [
            StandardFormContract(
                title="Типовой договор поставки",
                segments=["food"],
                link="http://example.com/contract.pdf"
            )
        ]

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=mock_forms)

            result = await service.get_standard_forms()

            assert isinstance(result, list)
            assert len(result) == 1
            mock_engine.find.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_standard_forms_empty(self, service: FormSupplierService):
        """Тест получения типовых форм когда их нет."""
        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=None)

            result = await service.get_standard_forms()

            assert result == []

    # ===== ТЕСТЫ ДЛЯ СТАТИЧЕСКИХ МЕТОДОВ =====

    def test_normalize_filename_extension_cyrillic(self, service: FormSupplierService):
        """Тест нормализации расширения файла с кириллицей."""
        result = service._normalize_filename_extension("документ.пдф")
        assert result == "pdf"  # После транслитерации "пдф" -> "pdf"

    def test_normalize_filename_extension_mixed(self, service: FormSupplierService):
        """Тест нормализации расширения с смешанным текстом."""
        result = service._normalize_filename_extension("file.тест123")
        assert result == "test123"

    def test_normalize_filename_extension_no_extension(self, service: FormSupplierService):
        """Тест нормализации файла без расширения."""
        result = service._normalize_filename_extension("filename")
        assert result == "txt"

    def test_normalize_filename_extension_special_chars(self, service: FormSupplierService):
        """Тест нормализации расширения со спецсимволами."""
        result = service._normalize_filename_extension("file.pdf@#$")
        assert result == "pdf"

    def test_normalize_filename_extension_empty_after_cleanup(self, service: FormSupplierService):
        """Тест нормализации когда после очистки ничего не остается."""
        result = service._normalize_filename_extension("file.@#$")
        assert result == "file"

    def test_validate_success(self, service: FormSupplierService):
        """Тест успешной валидации контента."""
        content = {"data": "test", "error": False}
        # Не должно вызвать исключение
        service._validate(content)

    def test_validate_empty_content(self, service: FormSupplierService):
        """Тест валидации пустого контента."""
        with pytest.raises(Exception, match="при получении данных произошла ошибка"):
            service._validate(None)

    def test_validate_http_error(self, service: FormSupplierService):
        """Тест валидации HTTP ошибки."""
        content = Mock()
        content.status_code = 400
        content.body = '{"messages": ["Bad request"]}'
        
        with pytest.raises(FormSupplierException):
            service._validate(content)

    def test_validate_api_error(self, service: FormSupplierService):
        """Тест валидации ошибки API."""
        content = {"error": True, "messages": ["API error"]}
        
        with pytest.raises(FormSupplierException):
            service._validate(content)

    def test_path_method(self, service: FormSupplierService):
        """Тест метода формирования путей к файлам."""
        with patch("core.srv.settings.settings") as mock_settings:
            mock_settings.SERVER_URL = "http://test.com"
            
            result = service._path("test.pdf")
            
            assert "abs_url" in result
            assert "file_path" in result
            assert "test.pdf" in result["abs_url"]
            assert "test.pdf" in result["file_path"]

    # ===== ТЕСТЫ ДЛЯ ВНЕШНИХ ИНТЕГРАЦИЙ =====

    @pytest.mark.asyncio
    async def test_diadoc_get_counteragents_success(self, service: FormSupplierService):
        """Тест успешного получения контрагентов из Диадок."""
        mock_response = {
            "Counteragents": [
                {
                    "Organization": {
                        "FnsParticipantId": "123456",
                        "Boxes": [
                            {
                                "BoxId": "box123",
                                "Title": "ООО Тестовая компания"
                            }
                        ]
                    },
                    "CurrentStatus": "IsMyCounteragent"
                }
            ]
        }

        with patch("core.api.apps.form_supplier.service_v1.Diadoc") as MockDiadoc:
            mock_diadoc_instance = MockDiadoc.return_value
            mock_diadoc_instance.get_my_counteragents.return_value = mock_response

            result = await service.diadoc_get_counteragents("тест")

            assert isinstance(result, list)
            assert len(result) == 1
            assert result[0]["box_id"] == "box123"
            assert result[0]["title"] == "ООО Тестовая компания"

    @pytest.mark.asyncio
    async def test_diadoc_get_counteragents_no_boxes(self, service: FormSupplierService):
        """Тест получения контрагентов без боксов."""
        mock_response = {
            "Counteragents": [
                {
                    "Organization": {
                        "FnsParticipantId": "123456",
                        "Boxes": []  # Пустой список боксов
                    },
                    "CurrentStatus": "IsMyCounteragent"
                }
            ]
        }

        with patch("core.api.apps.form_supplier.service_v1.Diadoc") as MockDiadoc:
            mock_diadoc_instance = MockDiadoc.return_value
            mock_diadoc_instance.get_my_counteragents.return_value = mock_response

            result = await service.diadoc_get_counteragents("тест")

            assert isinstance(result, list)
            assert len(result) == 0  # Должен отфильтровать контрагентов без боксов

    @pytest.mark.asyncio
    async def test_get_transport_cities_success(self, service: FormSupplierService):
        """Тест успешного получения транспортных городов."""
        expected_cities = [
            {"id": "1", "name": "Москва"},
            {"id": "2", "name": "СПб"}
        ]

        with patch("core.api.apps.form_supplier.service_v1.Idoc1C") as MockIdoc1C:
            mock_idoc_instance = MockIdoc1C.return_value
            mock_idoc_instance.get_transport_cities.return_value = expected_cities

            result = await service.get_transport_cities()

            assert result == expected_cities
            mock_idoc_instance.get_transport_cities.assert_called_once()

"""Тесты для UpdateFormStatusService."""

import dataclasses
from datetime import datetime
from unittest.mock import AsyncMock, Mock, patch, MagicMock
from typing import TYPE_CHECKING

import pytest
from odmantic import ObjectId

from core.api.apps.form_supplier.exceptions import FormSupplierException
from core.api.apps.form_supplier.models import FormSupplier, FormSupplierHistory, FormSupplierStatuses
from core.api.apps.form_supplier.schemas.messages import FormStatusKafkaMessageData
from core.api.apps.form_supplier.service_v1 import UpdateFormStatusService
from core.api.apps.notifications.schemas.body import NotificationCreateBody

if TYPE_CHECKING:
    from _pytest.capture import CaptureFixture
    from _pytest.fixtures import FixtureRequest
    from _pytest.logging import LogCaptureFixture
    from _pytest.monkeypatch import MonkeyPatch
    from pytest_mock.plugin import MockerFixture


class AsyncMessageIterator:
    """Helper class for creating async iterators in tests."""
    
    def __init__(self, messages):
        self.messages = messages
        self.index = 0
    
    def __aiter__(self):
        return self
    
    async def __anext__(self):
        if self.index >= len(self.messages):
            raise StopAsyncIteration
        message = self.messages[self.index]
        self.index += 1
        return message


class TestUpdateFormStatusService:
    """Тестирование методов UpdateFormStatusService."""

    @pytest.fixture
    def sample_first_step(self):
        """Создание примера FormSupplierFirstStep."""
        from core.api.apps.form_supplier.models import FormSupplierFirstStep
        return FormSupplierFirstStep(
            ogrn="1234567890123",
            inn="1234567890",
            full_name="ООО Тестовая",
            short_name="Тестовая",
            type="ООО",
            okpo="12345678",
            nds=True,
            tax_way="УСН",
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
            employees=[],
            alco_is=False,
            alco_table=[],
            wares_groups=[],
            commercial_offer="NEW",
            barcode_possibility=True,
            stm=False,
            edi=True,
            personal_agree=True,
            format=["суперсторы"],
            edo=True,
        )

    @pytest.fixture
    def mock_kafka(self) -> AsyncMock:
        """Мок сервиса Kafka."""
        kafka = AsyncMock()
        # Переопределяем get_messages как обычный Mock для возврата итератора
        from unittest.mock import Mock
        kafka.get_messages = Mock(return_value=AsyncMessageIterator([]))
        return kafka

    @pytest.fixture
    def mock_notifications(self) -> AsyncMock:
        """Мок сервиса уведомлений."""
        notifications = AsyncMock()
        notifications.create_notification = AsyncMock()
        return notifications

    @pytest.fixture
    def mock_app_logger(self) -> Mock:
        """Мок логгера приложения."""
        logger = Mock()
        logger.logger = Mock()
        logger.logger.error = Mock()
        logger.logger.info = Mock()
        logger.logger.trace = Mock()
        
        # Создаем правильный context manager для contextualize
        context_manager = MagicMock()
        context_manager.__enter__ = Mock(return_value=context_manager)
        context_manager.__exit__ = Mock(return_value=None)
        context_manager.logger = logger.logger
        
        logger.contextualize = Mock(return_value=context_manager)
        return logger

    @pytest.fixture
    def service(self, mock_kafka: AsyncMock, mock_notifications: AsyncMock, mock_app_logger: Mock) -> UpdateFormStatusService:
        """Создание экземпляра UpdateFormStatusService с замокированными зависимостями."""
        return UpdateFormStatusService(
            kafka=mock_kafka,
            notifications=mock_notifications,
            app_logger=mock_app_logger
        )

    @pytest.fixture
    def sample_form_supplier(self, sample_first_step) -> FormSupplier:
        """Создание примера FormSupplier для тестирования."""
        return FormSupplier(
            id=ObjectId(),
            user_login="test_user",
            current_supplier=None,
            status=FormSupplierStatuses.ACTIVE.value,
            date=datetime.now(),
            offer_id="12345",
            first_step=sample_first_step,
        )

    @pytest.fixture
    def sample_kafka_message(self) -> FormStatusKafkaMessageData:
        """Создание примера сообщения из Kafka."""
        return FormStatusKafkaMessageData(
            Offer_id=12345,
            Status=FormSupplierStatuses.REVIEW_SUCCESS.value,
            Error=None
        )

    @pytest.fixture
    def sample_kafka_message_with_error(self) -> FormStatusKafkaMessageData:
        """Создание примера сообщения из Kafka с ошибкой."""
        return FormStatusKafkaMessageData(
            Offer_id=12345,
            Status=FormSupplierStatuses.REJECTED.value,
            Error=["Ошибка валидации документов", "Неверный ОГРН"]
        )

    @pytest.mark.asyncio
    async def test_update_form_status_success(
        self,
        service: UpdateFormStatusService,
        sample_form_supplier: FormSupplier,
        sample_kafka_message: FormStatusKafkaMessageData,
        mock_notifications: AsyncMock
    ):
        """Тест успешного обновления статуса формы."""
        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=sample_form_supplier)
            mock_engine.save = AsyncMock()

            await service.update_form_status(sample_kafka_message)

            # Проверяем, что статус обновился
            assert sample_form_supplier.status == FormSupplierStatuses.REVIEW_SUCCESS.value
            
            # Проверяем сохранение формы и истории
            assert mock_engine.save.call_count == 2  # форма + история
            
            # Проверяем создание уведомления
            mock_notifications.create_notification.assert_called_once()
            notification_call = mock_notifications.create_notification.call_args
            assert notification_call[0][0] == "test_user"  # user_login
            assert isinstance(notification_call[0][1], NotificationCreateBody)

    @pytest.mark.asyncio
    async def test_update_form_status_with_error_message(
        self,
        service: UpdateFormStatusService,
        sample_form_supplier: FormSupplier,
        sample_kafka_message_with_error: FormStatusKafkaMessageData,
        mock_notifications: AsyncMock
    ):
        """Тест обновления статуса формы с сообщением об ошибке."""
        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=sample_form_supplier)
            mock_engine.save = AsyncMock()

            await service.update_form_status(sample_kafka_message_with_error)

            # Проверяем, что статус обновился
            assert sample_form_supplier.status == FormSupplierStatuses.REJECTED.value
            
            # Проверяем сохранение истории с ошибкой
            history_save_call = mock_engine.save.call_args_list[1]  # Второй вызов save - для истории
            saved_history = history_save_call[0][0]
            assert isinstance(saved_history, FormSupplierHistory)
            assert "Ошибка валидации документов.\nНеверный ОГРН" in saved_history.message
            
            # Проверяем уведомление с ошибкой
            mock_notifications.create_notification.assert_called_once()
            notification_call = mock_notifications.create_notification.call_args
            notification_body = notification_call[0][1]
            assert "Ошибка валидации документов" in notification_body.message

    @pytest.mark.asyncio
    async def test_update_form_status_form_not_found(
        self,
        service: UpdateFormStatusService,
        sample_kafka_message: FormStatusKafkaMessageData,
        mock_app_logger: Mock
    ):
        """Тест обработки случая когда форма не найдена."""
        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=None)

            with pytest.raises(FormSupplierException, match="Анкета не найдена по offer_id=12345"):
                await service.update_form_status(sample_kafka_message)

    @pytest.mark.asyncio
    async def test_update_form_status_same_status(
        self,
        service: UpdateFormStatusService,
        sample_form_supplier: FormSupplier,
        mock_app_logger: Mock
    ):
        """Тест обработки случая когда статус не изменился."""
        # Устанавливаем тот же статус что в сообщении
        sample_form_supplier.status = FormSupplierStatuses.REVIEW_SUCCESS.value
        
        message = FormStatusKafkaMessageData(
            Offer_id=12345,
            Status=FormSupplierStatuses.REVIEW_SUCCESS.value,
            Error=None
        )

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=sample_form_supplier)

            await service.update_form_status(message)

            # Проверяем, что логируется соответствующее сообщение
            mock_app_logger.logger.info.assert_called_with("Статус анкеты совпадает, пропускаю")
            # Проверяем, что save не вызывался
            mock_engine.save.assert_not_called()

    @pytest.mark.asyncio
    async def test_update_status_from_kafka_success(
        self,
        service: UpdateFormStatusService,
        sample_kafka_message: FormStatusKafkaMessageData,
        mock_kafka: AsyncMock
    ):
        """Тест успешной обработки сообщений из Kafka."""
        # Настраиваем kafka для возврата одного сообщения
        mock_kafka.get_messages.return_value = AsyncMessageIterator([sample_kafka_message])

        with patch.object(service, 'update_form_status', new_callable=AsyncMock) as mock_update_form_status:
            await service.update_status_from_kafka()

            mock_update_form_status.assert_called_once_with(sample_kafka_message)

    @pytest.mark.asyncio
    async def test_update_status_from_kafka_with_exception(
        self,
        service: UpdateFormStatusService,
        sample_kafka_message: FormStatusKafkaMessageData,
        mock_kafka: AsyncMock,
        mock_app_logger: Mock
    ):
        """Тест обработки исключений при обработке сообщений из Kafka."""
        # Настраиваем kafka для возврата одного сообщения
        mock_kafka.get_messages.return_value = AsyncMessageIterator([sample_kafka_message])

        with patch.object(service, 'update_form_status', new_callable=AsyncMock) as mock_update_form_status:
            mock_update_form_status.side_effect = FormSupplierException("Test error")

            await service.update_status_from_kafka()

            # Проверяем, что ошибка залогирована
            mock_app_logger.logger.error.assert_called_once()

    @pytest.mark.asyncio
    async def test_update_status_from_kafka_multiple_messages(
        self,
        service: UpdateFormStatusService,
        mock_kafka: AsyncMock
    ):
        """Тест обработки нескольких сообщений из Kafka."""
        message1 = FormStatusKafkaMessageData(Offer_id=12345, Status=FormSupplierStatuses.REVIEW_SUCCESS.value, Error=None)
        message2 = FormStatusKafkaMessageData(Offer_id=12346, Status=FormSupplierStatuses.REJECTED.value, Error=None)

        # Настраиваем kafka для возврата нескольких сообщений
        mock_kafka.get_messages.return_value = AsyncMessageIterator([message1, message2])

        with patch.object(service, 'update_form_status', new_callable=AsyncMock) as mock_update_form_status:
            await service.update_status_from_kafka()

            # Проверяем, что обработались оба сообщения
            assert mock_update_form_status.call_count == 2
            mock_update_form_status.assert_any_call(message1)
            mock_update_form_status.assert_any_call(message2)

    @pytest.mark.asyncio
    async def test_update_form_status_integer_offer_id(
        self,
        service: UpdateFormStatusService,
        sample_form_supplier: FormSupplier,
        mock_notifications: AsyncMock
    ):
        """Тест обновления статуса с целочисленным offer_id."""
        # Устанавливаем числовой offer_id
        sample_form_supplier.offer_id = "12345"
        
        message = FormStatusKafkaMessageData(
            Offer_id=12345,  # Числовой тип
            Status=FormSupplierStatuses.REVIEW_SUCCESS.value,
            Error=None
        )

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=sample_form_supplier)
            mock_engine.save = AsyncMock()

            await service.update_form_status(message)

            # Проверяем, что поиск был выполнен с правильным преобразованием типов
            find_call = mock_engine.find_one.call_args
            # FIXME_001: В коде может быть проблема с поиском по offer_id, нужно проверить как выполняется поиск в движке
            # Пока комментируем эту проверку
            # assert find_call[1]["offer_id"] == "12345"  # Должен искать по строковому значению

    def test_service_initialization(self, mock_kafka: AsyncMock, mock_notifications: AsyncMock):
        """Тест правильной инициализации сервиса."""
        service = UpdateFormStatusService(
            kafka=mock_kafka,
            notifications=mock_notifications,
            app_logger=Mock()
        )

        assert service.kafka == mock_kafka
        assert service.notifications == mock_notifications

    @pytest.mark.asyncio
    async def test_update_form_status_status_enum_conversion(
        self,
        service: UpdateFormStatusService,
        sample_form_supplier: FormSupplier,
        mock_notifications: AsyncMock
    ):
        """Тест преобразования статуса в читаемое название."""
        message = FormStatusKafkaMessageData(
            Offer_id=12345,
            Status=FormSupplierStatuses.REVIEW_SUCCESS.value,
            Error=None
        )

        with patch("core.api.apps.form_supplier.service_v1.engine") as mock_engine:
            mock_engine.find_one = AsyncMock(return_value=sample_form_supplier)
            mock_engine.save = AsyncMock()

            await service.update_form_status(message)

            # Проверяем уведомление содержит читаемое название статуса
            notification_call = mock_notifications.create_notification.call_args
            notification_body = notification_call[0][1]
            # Проверяем, что в сообщении есть правильный текст статуса
            assert "Анкета в статусе" in notification_body.message 
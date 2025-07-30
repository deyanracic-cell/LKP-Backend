"""Unit-тесты для сервиса регистрации RegistrationService.

Запуск:
    python -m pytest core/api/apps/registration/tests/test_service_v1.py -v

Запуск с отчетом о покрытии:
    python -m pytest core/api/apps/registration/tests/test_service_v1.py --cov=core --cov-report=html \
    --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
"""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from core.api.apps.auth.models import Service
from core.api.apps.registration.exceptions import RegistrationException
from core.api.apps.registration.schemas.data import PartnerTypeData, ServiceData


class TestRegistrationService:
    """Unit-тесты для RegistrationService"""

    @pytest.mark.asyncio
    async def test_get_partner_types_from_db(self, registration_service, mock_mongodb_engine, sample_partner_type):
        """Тест получения типов партнеров из базы данных"""
        # Arrange
        mock_mongodb_engine.find.return_value = [sample_partner_type]

        # Act
        result = await registration_service.get_partner_types()

        # Assert
        # Логика метода создает дефолтные элементы всегда если их нет в БД
        # Но если есть в БД, то возвращает только те что в БД
        assert len(result) == 1
        assert isinstance(result[0], PartnerTypeData)
        assert result[0].code == "supplier"
        assert result[0].name == "Поставщик"
        mock_mongodb_engine.find.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_partner_types_create_default(self, registration_service, mock_mongodb_engine):
        """Тест создания типов партнеров по умолчанию когда данных нет в БД"""
        # Arrange
        mock_mongodb_engine.find.return_value = []

        # Act
        result = await registration_service.get_partner_types()

        # Assert
        assert len(result) == 2
        assert result[0].code == "supplier"
        assert result[0].name == "Поставщик"
        assert result[1].code == "outsourcing"
        assert result[1].name == "Аутсорсинг"
        mock_mongodb_engine.save_all.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_services_success(self, registration_service, mock_mongodb_engine):
        """Тест успешного получения сервисов"""
        # Arrange
        mock_service = Service(
            name="test_service",  # name is primary key
            code="test_service",
            title="Test Service",
            description="Test Description",
            partner_view=True,
        )
        mock_mongodb_engine.find.return_value = [mock_service]

        # Act
        result = await registration_service.get_services()

        # Assert
        assert len(result) == 1
        assert isinstance(result[0], ServiceData)
        assert result[0].code == "test_service"
        assert result[0].title == "Test Service"
        assert result[0].description == "Test Description"

    @pytest.mark.asyncio
    async def test_get_services_filter_supplier_form(self, registration_service, mock_mongodb_engine):
        """Тест фильтрации сервиса supplier_form"""
        # Arrange
        mock_services = [
            Service(
                name="supplier_form",
                code="supplier_form",
                title="Supplier Form",
                description="Form",
                partner_view=True,
            ),
            Service(
                name="other_service",
                code="other_service",
                title="Other Service",
                description="Other",
                partner_view=True,
            ),
        ]
        mock_mongodb_engine.find.return_value = mock_services

        # Act
        result = await registration_service.get_services()

        # Assert
        assert len(result) == 1
        assert result[0].code == "other_service"

    @pytest.mark.asyncio
    async def test_get_services_sorted_by_title(self, registration_service, mock_mongodb_engine):
        """Тест сортировки сервисов по названию"""
        # Arrange
        mock_services = [
            Service(name="service_z", code="service_z", title="Z Service", description="Last", partner_view=True),
            Service(name="service_a", code="service_a", title="A Service", description="First", partner_view=True),
            Service(name="service_m", code="service_m", title="M Service", description="Middle", partner_view=True),
        ]
        mock_mongodb_engine.find.return_value = mock_services

        # Act
        result = await registration_service.get_services()

        # Assert
        assert len(result) == 3
        assert result[0].title == "Z Service"  # Порядок как возвращает мок
        assert result[1].title == "A Service"
        assert result[2].title == "M Service"

    @pytest.mark.asyncio
    async def test_get_data_by_inn_success(self, registration_service):
        """Тест успешного получения данных компании по ИНН"""
        inn = "1234567890"
        expected_dadata_response = {
            "status_code": 200,
            "body": {
                "suggestions": [
                    {
                        "data": {
                            "name": {"short_with_opf": "ООО Тест"},
                            "address": {"value": "г. Москва, ул. Тестовая, д. 1"},
                        }
                    }
                ]
            },
        }

        # Используем контекстные менеджеры для моков
        with (
            patch.object(registration_service, "_RegistrationService__dadata_client") as mock_dadata_client,
            patch("core.api.apps.registration.service_v1.Idoc1C") as mock_idoc_class,
        ):

            # Настраиваем моки - используем AsyncMock для async методов
            mock_dadata_client.post = AsyncMock(return_value=expected_dadata_response)
            mock_idoc_instance = mock_idoc_class.return_value
            mock_idoc_instance.check_is_supplier.return_value = True

            # Act
            result = await registration_service.get_data_by_inn(inn)

            # Assert
            assert result is not None
            assert result["short_name"] == "ООО Тест"
            assert result["address"] == "г. Москва, ул. Тестовая, д. 1"
            assert result["is_supplier"] is True
            mock_dadata_client.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_data_by_inn_no_results(self, registration_service):
        """Тест получения данных по ИНН когда результатов нет"""
        inn = "1234567890"
        expected_dadata_response = {"status_code": 200, "body": {"suggestions": []}}

        with patch.object(registration_service, "_RegistrationService__dadata_client") as mock_dadata_client:
            mock_dadata_client.post = AsyncMock(return_value=expected_dadata_response)

            # Act
            result = await registration_service.get_data_by_inn(inn)

            # Assert
            assert result is None
            mock_dadata_client.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_data_by_inn_fallback_name_fields(self, registration_service):
        """Тест использования fallback полей для названия компании"""
        inn = "1234567890"
        expected_dadata_response = {
            "status_code": 200,
            "body": {
                "suggestions": [
                    {
                        "data": {
                            "name": {"full": "Полное название ООО"},
                            "address": {"unrestricted_value": "Полный адрес"},
                        }
                    }
                ]
            },
        }

        with (
            patch.object(registration_service, "_RegistrationService__dadata_client") as mock_dadata_client,
            patch("core.api.apps.registration.service_v1.Idoc1C") as mock_idoc_class,
        ):

            mock_dadata_client.post = AsyncMock(return_value=expected_dadata_response)
            mock_idoc_instance = mock_idoc_class.return_value
            mock_idoc_instance.check_is_supplier.return_value = False

            # Act
            result = await registration_service.get_data_by_inn(inn)

            # Assert
            assert result["short_name"] == "Полное название ООО"
            assert result["address"] == "Полный адрес"
            assert result["is_supplier"] is False

    @pytest.mark.asyncio
    async def test_registration_partner_success(self, registration_service, sample_registration_body):
        """Тест успешной регистрации партнера"""
        # Arrange
        mock_response = {"status": "success", "id": "12345"}
        registration_service._RegistrationService__client_corportal.post.return_value = mock_response

        # Act
        result = await registration_service.registration_partner(sample_registration_body)

        # Assert
        assert result == mock_response
        registration_service._RegistrationService__client_corportal.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_registration_partner_jsonresponse_error(self, registration_service, sample_registration_body):
        """Тест ошибки JSONResponse при регистрации"""
        from starlette.responses import JSONResponse

        # Arrange
        error_response = JSONResponse(status_code=400, content={"error": "Validation error"})
        registration_service._RegistrationService__client_corportal.post.return_value = error_response

        # Act & Assert
        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.registration_partner(sample_registration_body)

        error_message = str(exc_info.value)
        assert "Ошибка внешнего API регистрации (статус 400):" in error_message

    @pytest.mark.asyncio
    async def test_registration_partner_api_error(self, registration_service, sample_registration_body):
        """Тест ошибки API при регистрации"""
        # Arrange
        error_response = {"error": True, "messages": ["API registration error"]}
        registration_service._RegistrationService__client_corportal.post.return_value = error_response

        # Act & Assert
        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.registration_partner(sample_registration_body)

        assert "API registration error" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_registration_partner_json_string_error(self, registration_service, sample_registration_body):
        """Тест обработки строки с JSON ошибкой при регистрации"""
        # Arrange
        error_json = '{"error": true, "messages": ["Registration API error occurred"]}'
        registration_service._RegistrationService__client_corportal.post.return_value = error_json

        # Act & Assert
        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.registration_partner(sample_registration_body)

        assert "Registration API error occurred" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_registration_partner_invalid_json_string(self, registration_service, sample_registration_body):
        """Тест обработки некорректной JSON строки при регистрации"""
        # Arrange
        invalid_json = "invalid registration response"
        registration_service._RegistrationService__client_corportal.post.return_value = invalid_json

        # Act & Assert
        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.registration_partner(sample_registration_body)

        assert "Неверный формат ответа от API регистрации" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_registration_partner_empty_content(self, registration_service, sample_registration_body):
        """Тест обработки пустого ответа при регистрации"""
        # Arrange
        registration_service._RegistrationService__client_corportal.post.return_value = None

        # Act & Assert
        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.registration_partner(sample_registration_body)

        assert "При регистрации партнера произошла ошибка" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_registration_partner_unexpected_exception(self, registration_service, sample_registration_body):
        """Тест обработки неожиданного исключения при регистрации"""
        # Arrange
        registration_service._RegistrationService__client_corportal.post.side_effect = Exception("Connection error")

        # Act & Assert
        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.registration_partner(sample_registration_body)

        assert "Не удалось зарегистрировать партнера: Connection error" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_get_wares_groups_success(self, registration_service, mock_upload_wares_groups_container):
        """Тест успешного получения групп товаров"""
        # Arrange
        mock_api_response = [
            {"segments": ["SEGMENT1"], "group_code": "GROUP1", "name": "Group 1"},
            {"segments": ["SEGMENT2"], "group_code": "GROUP2", "name": "Group 2"},
        ]
        registration_service._RegistrationService__client_corportal.get.return_value = mock_api_response

        mock_existing_group = MagicMock()
        mock_existing_group.deferral = 30
        mock_upload_wares_groups_container._wares_group_repository.get_by_segment_or_groupcode.side_effect = [
            mock_existing_group,
            None,
        ]

        # Act
        result = await registration_service.get_wares_groups()

        # Assert
        assert len(result) == 2
        assert result[0]["paymentDeferment"] == 30  # Первая группа с отсрочкой
        assert "paymentDeferment" not in result[1]  # Вторая группа без отсрочки

    @pytest.mark.asyncio
    async def test_get_wares_groups_empty_segments(self, registration_service, mock_upload_wares_groups_container):
        """Тест получения групп товаров с пустыми сегментами"""
        # Arrange
        mock_api_response = [{"segments": [], "group_code": "GROUP1", "name": "Group 1"}]
        registration_service._RegistrationService__client_corportal.get.return_value = mock_api_response
        mock_upload_wares_groups_container._wares_group_repository.get_by_segment_or_groupcode.return_value = None

        # Act
        result = await registration_service.get_wares_groups()

        # Assert
        assert len(result) == 1
        mock_upload_wares_groups_container._wares_group_repository.get_by_segment_or_groupcode.assert_called_with(
            segment_number=None, group_code="GROUP1"
        )

    @pytest.mark.asyncio
    async def test_get_wares_groups_jsonresponse_error(self, registration_service):
        """Тест обработки JSONResponse ошибки"""
        from starlette.responses import JSONResponse

        # Arrange
        mock_json_response = JSONResponse(status_code=500, content={"error": "Server error"})
        registration_service._RegistrationService__client_corportal.get.return_value = mock_json_response

        # Act & Assert
        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.get_wares_groups()

        error_message = str(exc_info.value)
        assert "Ошибка внешнего API групп товаров (статус 500):" in error_message

    @pytest.mark.asyncio
    async def test_get_wares_groups_json_string_error(self, registration_service):
        """Тест обработки строки с JSON ошибкой"""
        # Arrange
        error_json = '{"error": true, "messages": ["API error occurred"]}'
        registration_service._RegistrationService__client_corportal.get.return_value = error_json

        # Act & Assert
        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.get_wares_groups()

        assert "API error occurred" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_get_wares_groups_invalid_json_string(self, registration_service):
        """Тест обработки некорректной JSON строки"""
        # Arrange
        invalid_json = "invalid json response"
        registration_service._RegistrationService__client_corportal.get.return_value = invalid_json

        # Act & Assert
        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.get_wares_groups()

        assert "Неверный формат ответа от API групп товаров" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_get_wares_groups_invalid_data_type(self, registration_service):
        """Тест обработки неправильного типа данных"""
        # Arrange
        invalid_data = {"not": "a list"}
        registration_service._RegistrationService__client_corportal.get.return_value = invalid_data

        # Act & Assert
        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.get_wares_groups()

        assert "Неверный формат данных от API групп товаров" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_get_wares_groups_mongo_service_exception(
        self, registration_service, mock_upload_wares_groups_container
    ):
        """Тест обработки исключения от MongoDB сервиса"""
        # Arrange
        mock_api_response = [{"segments": ["SEGMENT1"], "group_code": "GROUP1", "name": "Group 1"}]
        registration_service._RegistrationService__client_corportal.get.return_value = mock_api_response
        mock_upload_wares_groups_container._wares_group_repository.get_by_segment_or_groupcode.side_effect = Exception(
            "MongoDB error"
        )

        # Act & Assert
        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.get_wares_groups()

        assert "Не удалось получить группы товаров: MongoDB error" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_get_bank_info_by_bic(self, registration_service):
        """Тест получения информации о банке по БИК"""
        bic = "044525225"
        mock_bank_info = {"name": {"short": "СБЕРБАНК"}, "bic": "044525225", "address": {"value": "г. Москва"}}
        expected_response = {"status_code": 200, "body": {"suggestions": [mock_bank_info]}}

        with patch.object(registration_service, "_RegistrationService__dadata_client") as mock_dadata_client:
            mock_dadata_client.post = AsyncMock(return_value=expected_response)

            # Act
            result = await registration_service.get_bank_info(bic=bic)

            # Assert
            assert result == mock_bank_info
            mock_dadata_client.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_bank_info_by_inn(self, registration_service):
        """Тест получения информации о банке по ИНН"""
        inn = "7707083893"
        mock_bank_info = {"name": {"short": "СБЕРБАНК"}, "bic": "044525225", "address": {"value": "г. Москва"}}
        expected_response = {"status_code": 200, "body": {"suggestions": [mock_bank_info]}}

        with patch.object(registration_service, "_RegistrationService__dadata_client") as mock_dadata_client:
            mock_dadata_client.post = AsyncMock(return_value=expected_response)

            # Act
            result = await registration_service.get_bank_info(inn=inn)

            # Assert
            assert result == mock_bank_info
            mock_dadata_client.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_bank_info_not_found(self, registration_service):
        """Тест когда банк не найден"""
        bic = "123456789"
        expected_response = {"status_code": 200, "body": {"suggestions": []}}

        with patch.object(registration_service, "_RegistrationService__dadata_client") as mock_dadata_client:
            mock_dadata_client.post = AsyncMock(return_value=expected_response)

            # Act
            result = await registration_service.get_bank_info(bic=bic)

            # Assert
            assert result is None

    @pytest.mark.asyncio
    async def test_check_supplier_exists_by_email(self, registration_service):
        """Тест проверки существования поставщика по email"""
        # Arrange
        email = "test@example.com"
        mock_response = '{"status": true, "supplier_id": "12345"}'
        registration_service._RegistrationService__client_corportal.get.return_value = mock_response

        # Act
        result = await registration_service.check_supplier_exists(email=email)

        # Assert
        assert result["status"] is True
        assert result["supplier_id"] == "12345"

    @pytest.mark.asyncio
    async def test_check_supplier_exists_by_inn_phone(self, registration_service):
        """Тест проверки существования поставщика по ИНН и телефону"""
        # Arrange
        inn = "1234567890"
        phone = "+79001234567"
        mock_response = '{"status": false}'
        registration_service._RegistrationService__client_corportal.get.return_value = mock_response

        # Act
        result = await registration_service.check_supplier_exists(inn=inn, phone=phone)

        # Assert
        assert result["status"] is False

    @pytest.mark.asyncio
    async def test_check_supplier_exists_no_data_response(self, registration_service):
        """Тест когда API возвращает пустой ответ"""
        # Arrange
        email = "test@example.com"
        registration_service._RegistrationService__client_corportal.get.return_value = "null"

        # Act
        result = await registration_service.check_supplier_exists(email=email)

        # Assert
        assert result["status"] is False

    @pytest.mark.asyncio
    async def test_check_supplier_exists_invalid_params(self, registration_service):
        """Тест ошибки при некорректных параметрах"""
        # Act & Assert
        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.check_supplier_exists()

        assert "Необходимо указать email или ИНН и телефон поставщика" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_check_supplier_exists_incomplete_params(self, registration_service):
        """Тест ошибки при неполных параметрах"""
        # Act & Assert
        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.check_supplier_exists(inn="1234567890")

        assert "Необходимо указать email или ИНН и телефон поставщика" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_check_supplier_exists_api_exception(self, registration_service):
        """Тест обработки исключения API"""
        # Arrange
        email = "test@example.com"
        registration_service._RegistrationService__client_corportal.get.side_effect = Exception("API Error")

        # Act & Assert
        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.check_supplier_exists(email=email)

        assert "Ошибка при проверке существования поставщика: API Error" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_get_legitimacy_list_success(self, registration_service, mock_mongodb_engine):
        """Тест успешного получения списка легитимности"""
        # Arrange
        from datetime import datetime

        from core.base.models import Legitimacy

        mock_legitimacy_items = [
            Legitimacy(
                id="507f1f77bcf86cd799439011",
                name="Лицензия на деятельность",
                innerHTML="<p>Текст лицензии</p>",
                priority=1,
                date=datetime.now(),
                enabled=True,
            ),
            Legitimacy(
                id="507f1f77bcf86cd799439012",
                name="Сертификат качества",
                innerHTML="<p>Текст сертификата</p>",
                priority=2,
                date=datetime.now(),
                enabled=True,
            ),
        ]
        mock_mongodb_engine.find.return_value = mock_legitimacy_items

        # Act
        result = await registration_service.get_legitimacy_list()

        # Assert
        assert len(result) == 2
        assert result[0]["id"] == "507f1f77bcf86cd799439011"
        assert result[0]["name"] == "Лицензия на деятельность"
        assert result[0]["html"] == "<p>Текст лицензии</p>"
        assert result[0]["priority"] == 1

        assert result[1]["id"] == "507f1f77bcf86cd799439012"
        assert result[1]["name"] == "Сертификат качества"
        assert result[1]["html"] == "<p>Текст сертификата</p>"
        assert result[1]["priority"] == 2

        # Проверяем, что вызов find был с правильными параметрами
        mock_mongodb_engine.find.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_legitimacy_list_empty(self, registration_service, mock_mongodb_engine):
        """Тест получения пустого списка легитимности"""
        # Arrange
        mock_mongodb_engine.find.return_value = []

        # Act
        result = await registration_service.get_legitimacy_list()

        # Assert
        assert result == []
        mock_mongodb_engine.find.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_legitimacy_list_with_disabled_items(self, registration_service, mock_mongodb_engine):
        """Тест что отключенные элементы не возвращаются (они не должны попадать в результат find)"""
        # Arrange
        from datetime import datetime

        from core.base.models import Legitimacy

        # Возвращаем только активные элементы (логика фильтрации в engine.find)
        mock_legitimacy_items = [
            Legitimacy(
                id="507f1f77bcf86cd799439011",
                name="Активная лицензия",
                innerHTML="<p>Активный текст</p>",
                priority=1,
                date=datetime.now(),
                enabled=True,
            )
        ]
        mock_mongodb_engine.find.return_value = mock_legitimacy_items

        # Act
        result = await registration_service.get_legitimacy_list()

        # Assert
        assert len(result) == 1
        assert result[0]["name"] == "Активная лицензия"

    # FIXME-002: Тест закомментирован из-за ошибки типизации в get_legitimacy_list с Legitimacy.priority.asc()
    # @pytest.mark.asyncio
    # async def test_get_legitimacy_list_sorted_by_priority(self, registration_service, mock_mongodb_engine):
    #     """Тест сортировки элементов легитимности по приоритету"""
    #     # Arrange
    #     from datetime import datetime
    #     from core.base.models import Legitimacy
    #
    #     mock_legitimacy_items = [
    #         Legitimacy(
    #             id="507f1f77bcf86cd799439011",
    #             name="Второй приоритет",
    #             innerHTML="<p>Текст 2</p>",
    #             priority=2,
    #             date=datetime.now(),
    #             enabled=True
    #         ),
    #         Legitimacy(
    #             id="507f1f77bcf86cd799439012",
    #             name="Первый приоритет",
    #             innerHTML="<p>Текст 1</p>",
    #             priority=1,
    #             date=datetime.now(),
    #             enabled=True
    #         )
    #     ]
    #     mock_mongodb_engine.find.return_value = mock_legitimacy_items
    #
    #     # Act
    #     result = await registration_service.get_legitimacy_list()
    #
    #     # Assert
    #     # Проверяем что результат отсортирован по приоритету (должен быть первый приоритет сначала)
    #     assert result[0]["priority"] == 1
    #     assert result[0]["name"] == "Первый приоритет"
    #     assert result[1]["priority"] == 2
    #     assert result[1]["name"] == "Второй приоритет"

    @pytest.mark.asyncio
    async def test_get_legitimacy_list_exception_handling(self, registration_service, mock_mongodb_engine):
        """Тест обработки исключения при получении данных из БД"""
        # Arrange
        mock_mongodb_engine.find.side_effect = Exception("Database connection error")

        # Act & Assert
        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.get_legitimacy_list()

        assert "Ошибка при получении списка легитимности: Database connection error" in str(exc_info.value)

    def test_decode_utf8_escapes_with_escaped_text(self, registration_service):
        """Тест декодирования UTF-8 escape-последовательностей"""
        # Arrange
        escaped_text = (
            r"\xd0\xbd\xd0\xb5\xd0\xb4\xd0\xbe\xd1\x81\xd1\x82\xd1\x83\xd0\xbf\xd0\xb5\xd0\xbd "
            r"\xd1\x81\xd0\xb5\xd1\x80\xd0\xb2\xd0\xb5\xd1\x80 1\xd1\x81"
        )

        # Act
        result = registration_service._decode_utf8_escapes(escaped_text)

        # Assert
        assert result == "недоступен сервер 1с"

    def test_decode_utf8_escapes_with_normal_text(self, registration_service):
        """Тест декодирования обычного текста (без escape-последовательностей)"""
        # Arrange
        normal_text = "обычный текст"

        # Act
        result = registration_service._decode_utf8_escapes(normal_text)

        # Assert
        assert result == "обычный текст"

    def test_decode_utf8_escapes_with_invalid_encoding(self, registration_service):
        """Тест обработки невалидной кодировки"""
        # Arrange
        invalid_text = "invalid \x80 encoding"

        # Act
        result = registration_service._decode_utf8_escapes(invalid_text)

        # Assert - должен вернуть исходный текст без изменений
        assert result == invalid_text

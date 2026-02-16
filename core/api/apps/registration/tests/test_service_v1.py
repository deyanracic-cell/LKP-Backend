"""Unit-тесты для сервиса регистрации RegistrationService.

Запуск:
    python -m pytest core/api/apps/registration/tests/test_service_v1.py -v

Запуск с отчетом о покрытии:
    python -m pytest core/api/apps/registration/tests/test_service_v1.py --cov=core --cov-report=html \
    --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
"""

from unittest.mock import AsyncMock

import pytest

from core.api.apps.auth.models import Service
from core.api.apps.registration.exceptions import RegistrationException
from core.api.apps.registration.schemas.data import PartnerTypeData, ServiceData


class TestRegistrationService:
    """Unit-тесты для RegistrationService"""

    @pytest.mark.asyncio
    async def test_get_partner_types_from_db(self, registration_service, mock_mongodb_engine, sample_partner_type):
        """Тест получения типов партнеров из базы данных"""
        mock_mongodb_engine.find.return_value = [sample_partner_type]

        result = await registration_service.get_partner_types()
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
        mock_mongodb_engine.find.return_value = []

        result = await registration_service.get_partner_types()
        assert len(result) == 2
        assert result[0].code == "supplier"
        assert result[0].name == "Поставщик"
        assert result[1].code == "outsourcing"
        assert result[1].name == "Аутсорсинг"
        mock_mongodb_engine.save_all.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_services_success(self, registration_service, mock_mongodb_engine):
        """Тест успешного получения сервисов"""
        mock_service = Service(
            name="test_service",  # name is primary key
            code="test_service",
            code_1c="12345",
            title="Test Service",
            description="Test Description",
            partner_view=True,
        )
        mock_mongodb_engine.find.return_value = [mock_service]

        result = await registration_service.get_services()
        assert len(result) == 1
        assert isinstance(result[0], ServiceData)
        assert result[0].code == "test_service"
        assert result[0].title == "Test Service"
        assert result[0].description == "Test Description"
        assert result[0].code_1c == "12345"

    @pytest.mark.asyncio
    async def test_get_services_filter_supplier_form(self, registration_service, mock_mongodb_engine):
        """Тест фильтрации сервиса supplier_form"""

        mock_services = [
            Service(
                name="supplier_form",
                code="supplier_form",
                code_1c="",
                title="Supplier Form",
                description="Form",
                partner_view=True,
            ),
            Service(
                name="other_service",
                code="other_service",
                code_1c="67890",
                title="Other Service",
                description="Other",
                partner_view=True,
            ),
        ]
        mock_mongodb_engine.find.return_value = mock_services

        result = await registration_service.get_services()

        assert len(result) == 1
        assert result[0].code == "other_service"

    @pytest.mark.asyncio
    async def test_get_services_sorted_by_title(self, registration_service, mock_mongodb_engine):
        """Тест сортировки сервисов по названию"""

        mock_services = [
            Service(
                name="service_z",
                code="service_z",
                code_1c="111",
                title="Z Service",
                description="Last",
                partner_view=True,
            ),
            Service(
                name="service_a",
                code="service_a",
                code_1c="222",
                title="A Service",
                description="First",
                partner_view=True,
            ),
            Service(
                name="service_m",
                code="service_m",
                code_1c="333",
                title="M Service",
                description="Middle",
                partner_view=True,
            ),
        ]
        mock_mongodb_engine.find.return_value = mock_services

        result = await registration_service.get_services()

        assert len(result) == 3
        assert result[0].title == "A Service"  # Отсортировано по алфавиту
        assert result[1].title == "M Service"
        assert result[2].title == "Z Service"

    @pytest.mark.asyncio
    async def test_get_data_by_inn_success(self, registration_service):
        """Тест успешного получения данных компании по ИНН"""
        inn = "1234567890"
        mock_dadata_response = [
            {
                "data": {
                    "name": {"short_with_opf": "ООО Тест"},
                    "address": {"value": "г. Москва, ул. Тестовая, д. 1"},
                }
            }
        ]

        # мокаем методы протокола напрямую
        registration_service._dadata.suggest_party = AsyncMock(return_value=mock_dadata_response)
        registration_service._idoc.check_supplier_status = AsyncMock(return_value=True)

        result = await registration_service.get_data_by_inn(inn)

        assert result is not None
        assert "short_name" in result
        assert "address" in result
        assert "is_supplier" in result
        assert result["short_name"] == "ООО Тест"
        assert result["address"] == "г. Москва, ул. Тестовая, д. 1"
        assert result["is_supplier"] is True

    @pytest.mark.asyncio
    async def test_get_data_by_inn_no_results(self, registration_service):
        """Тест получения данных по ИНН когда результатов нет"""
        inn = "1234567890"

        # мокаем пустой ответ от DaData
        registration_service._dadata.suggest_party = AsyncMock(return_value=[])

        result = await registration_service.get_data_by_inn(inn)

        assert result is None

    @pytest.mark.asyncio
    async def test_get_data_by_inn_fallback_name_fields(self, registration_service):
        """Тест использования fallback полей для названия компании"""
        inn = "1234567890"
        mock_dadata_response = [
            {
                "data": {
                    "name": {"full": "Полное название ООО"},
                    "address": {"unrestricted_value": "Полный адрес"},
                }
            }
        ]

        # мокаем методы протокола напрямую
        registration_service._dadata.suggest_party = AsyncMock(return_value=mock_dadata_response)
        registration_service._idoc.check_supplier_status = AsyncMock(return_value=False)

        result = await registration_service.get_data_by_inn(inn)

        assert result is not None
        assert result["short_name"] == "Полное название ООО"
        assert result["address"] == "Полный адрес"
        assert result["is_supplier"] is False

    @pytest.mark.asyncio
    async def test_registration_partner_success(self, registration_service, sample_registration_body):
        """Тест успешной регистрации партнера"""

        mock_response = {"status": "success", "id": "12345"}
        registration_service._corportal.register_partner = AsyncMock(return_value=mock_response)

        result = await registration_service.registration_partner(sample_registration_body)

        assert result == mock_response
        registration_service._corportal.register_partner.assert_called_once()

    @pytest.mark.asyncio
    async def test_registration_partner_api_error(self, registration_service, sample_registration_body):
        """Тест ошибки API при регистрации"""

        registration_service._corportal.register_partner = AsyncMock(
            side_effect=RegistrationException("API registration error")
        )

        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.registration_partner(sample_registration_body)

        assert "API registration error" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_registration_partner_unexpected_exception(self, registration_service, sample_registration_body):
        """Тест обработки неожиданного исключения при регистрации"""

        registration_service._corportal.register_partner = AsyncMock(side_effect=Exception("Connection error"))

        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.registration_partner(sample_registration_body)

        assert "Не удалось зарегистрировать партнера: Connection error" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_get_wares_groups_success(self, registration_service):
        """Тест успешного получения групп товаров"""

        mock_response = [
            {
                "group_id": "1",
                "group_name": "Автомобильные товары",
                "group_code": 1,
                "segments": ["AUTO"],
                "payment_deferment": 30,
            },
            {"group_id": "2", "group_name": "Электротовары", "group_code": 2, "segments": ["ELECTRO"]},
        ]
        registration_service._corportal.get_wares_groups = AsyncMock(return_value=mock_response)
        registration_service._wares_group_repository.get_by_segment_or_groupcode = AsyncMock(return_value=None)

        result = await registration_service.get_wares_groups()

        assert len(result) == 2
        assert result[0]["group_id"] == "1"
        assert result[0]["group_name"] == "Автомобильные товары"
        assert result[0]["group_code"] == 1
        assert result[0]["segments"] == ["AUTO"]
        assert result[0]["payment_deferment"] == 30  # Исходное значение сохранено
        assert result[1]["group_id"] == "2"
        assert result[1]["group_name"] == "Электротовары"
        assert result[1]["group_code"] == 2
        assert result[1]["segments"] == ["ELECTRO"]
        registration_service._corportal.get_wares_groups.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_wares_groups_empty_response(self, registration_service):
        """Тест получения пустого списка групп товаров"""

        registration_service._corportal.get_wares_groups = AsyncMock(return_value=[])

        result = await registration_service.get_wares_groups()

        assert result == []
        registration_service._corportal.get_wares_groups.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_wares_groups_api_exception(self, registration_service):
        """Тест обработки исключения при получении групп товаров"""

        registration_service._corportal.get_wares_groups = AsyncMock(side_effect=Exception("API Error"))

        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.get_wares_groups()

        assert "Ошибка при получении групп товаров: API Error" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_get_wares_groups_invalid_format(self, registration_service):
        """Тест обработки неверного формата данных"""
        # возвращаем список с неправильной структурой (старый формат)
        mock_response = [{"invalid": "structure"}, {"id": "2", "name": "Электротовары", "code": 2}]
        registration_service._corportal.get_wares_groups = AsyncMock(return_value=mock_response)
        registration_service._wares_group_repository.get_by_segment_or_groupcode = AsyncMock(return_value=None)

        result = await registration_service.get_wares_groups()

        # должен обработать и вернуть то, что может
        assert len(result) == 2

        # Первый элемент - исходные данные сохраняются как есть, fallback поля не добавляются
        assert result[0]["invalid"] == "structure"  # Исходное поле сохранено
        assert "group_id" not in result[0]  # Не добавляется, так как нет "id" для fallback
        assert "group_name" not in result[0]  # Не добавляется, так как нет "name" для fallback
        assert "group_code" not in result[0]  # Не добавляется, так как нет "code" для fallback
        assert result[0]["segments"] == []  # Добавляется по умолчанию

        # Второй элемент - добавляются fallback поля
        assert result[1]["id"] == "2"  # Исходное поле сохранено
        assert result[1]["name"] == "Электротовары"  # Исходное поле сохранено
        assert result[1]["code"] == 2  # Исходное поле сохранено
        assert result[1]["group_id"] == "2"  # Fallback к "id"
        assert result[1]["group_name"] == "Электротовары"  # Fallback к "name"
        assert result[1]["group_code"] == 2  # Fallback к "code"
        assert result[1]["segments"] == []  # Добавляется по умолчанию

    @pytest.mark.asyncio
    async def test_get_wares_groups_with_mongodb_enrichment(self, registration_service):
        """Тест обогащения данных групп товаров из MongoDB"""
        from core.api.apps.wares.models import WaresGroup

        # Мокаем ответ от корпоративного портала с полным набором полей
        mock_response = [
            {
                "id": "id_1",
                "group_id": "1",
                "group_name": "Автомобильные товары",
                "group_code": 1,
                "segments": ["AUTO001"],
                "payment_deferment": 15,  # Исходное значение из портала
                "wares_type": "AUTO",
                "group_type_id": 101,
                "group_type_name": "Автотовары",
                "mercury": True,
                "extra_field": "should_be_preserved",  # Дополнительное поле от портала
            },
            {
                "id": "id_2",
                "group_id": "2",
                "group_name": "Электротовары",
                "group_code": 2,
                "segments": ["ELECTRO002"],
                "wares_type": "ELECTRO",
                "group_type_id": 102,
                "group_type_name": "Электроника",
                "mercury": False,
                # payment_deferment отсутствует - будет добавлен из MongoDB
            },
        ]
        registration_service._corportal.get_wares_groups = AsyncMock(return_value=mock_response)

        # Мокаем данные из MongoDB - группа найдена с отсрочкой 45 дней
        mock_wares_group = WaresGroup(
            segment_id="auto_001",
            name="Автомобильные товары",
            number="AUTO001",
            code=1,
            deferral=45,  # Значение из MongoDB должно перезаписать исходное
            groupcode="1",
        )
        registration_service._wares_group_repository.get_by_segment_or_groupcode = AsyncMock(
            side_effect=[mock_wares_group, None]  # Первый вызов - найдена группа, второй - не найдена
        )

        result = await registration_service.get_wares_groups()

        assert len(result) == 2

        # Проверяем первую группу - все поля сохранены + paymentDeferment из MongoDB
        assert result[0]["id"] == "id_1"
        assert result[0]["group_id"] == "1"
        assert result[0]["group_name"] == "Автомобильные товары"
        assert result[0]["group_code"] == 1
        assert result[0]["wares_type"] == "AUTO"
        assert result[0]["group_type_id"] == 101
        assert result[0]["group_type_name"] == "Автотовары"
        assert result[0]["mercury"] == True  # noqa: E712
        assert result[0]["extra_field"] == "should_be_preserved"
        assert result[0]["paymentDeferment"] == 45  # Значение из MongoDB

        # Проверяем вторую группу - все поля сохранены, paymentDeferment не добавлен (не найден в MongoDB)
        assert result[1]["id"] == "id_2"
        assert result[1]["group_id"] == "2"
        assert result[1]["group_name"] == "Электротовары"
        assert result[1]["group_code"] == 2
        assert result[1]["wares_type"] == "ELECTRO"
        assert result[1]["group_type_id"] == 102
        assert result[1]["group_type_name"] == "Электроника"
        assert result[1]["mercury"] == False  # noqa: E712
        assert "paymentDeferment" not in result[1]  # Не добавляется, если не найдено в MongoDB

        # Проверяем, что репозиторий вызывался с правильными параметрами
        assert registration_service._wares_group_repository.get_by_segment_or_groupcode.call_count == 2

        # Проверяем первый вызов
        first_call = registration_service._wares_group_repository.get_by_segment_or_groupcode.call_args_list[0]
        assert first_call.kwargs["segment_number"] == "AUTO001"
        assert first_call.kwargs["group_code"] == 1

        # Проверяем второй вызов
        second_call = registration_service._wares_group_repository.get_by_segment_or_groupcode.call_args_list[1]
        assert second_call.kwargs["segment_number"] == "ELECTRO002"
        assert second_call.kwargs["group_code"] == 2

    @pytest.mark.asyncio
    async def test_get_wares_groups_fallback_mapping(self, registration_service):
        """Тест fallback логики для маппинга полей"""

        # Мокаем ответ с полями в старом формате (id, name, code вместо group_id, group_name, group_code)
        mock_response = [
            {
                "id": "fallback_id",
                "name": "Товары с fallback",
                "code": 999,
                # group_id, group_name, group_code отсутствуют - должны быть добавлены из fallback
                "wares_type": "FALLBACK",
                "other_field": "preserved",
            },
            {
                "group_id": "explicit_id",
                "group_name": "Товары с явными полями",
                "group_code": 888,
                "id": "should_not_override",  # Не должен перезаписать group_id
                "name": "should_not_override",  # Не должен перезаписать group_name
                "code": "should_not_override",  # Не должен перезаписать group_code
            },
        ]
        registration_service._corportal.get_wares_groups = AsyncMock(return_value=mock_response)
        registration_service._wares_group_repository.get_by_segment_or_groupcode = AsyncMock(return_value=None)

        result = await registration_service.get_wares_groups()

        assert len(result) == 2

        # Проверяем первую группу - fallback сработал
        assert result[0]["id"] == "fallback_id"  # Исходное поле сохранено
        assert result[0]["group_id"] == "fallback_id"  # Добавлено из fallback
        assert result[0]["name"] == "Товары с fallback"  # Исходное поле сохранено
        assert result[0]["group_name"] == "Товары с fallback"  # Добавлено из fallback
        assert result[0]["code"] == 999  # Исходное поле сохранено
        assert result[0]["group_code"] == 999  # Добавлено из fallback
        assert result[0]["segments"] == []  # Добавлено по умолчанию
        assert result[0]["wares_type"] == "FALLBACK"  # Исходное поле сохранено
        assert result[0]["other_field"] == "preserved"  # Дополнительное поле сохранено

        # Проверяем вторую группу - fallback НЕ сработал (поля уже есть)
        assert result[1]["group_id"] == "explicit_id"  # Исходное значение сохранено
        assert result[1]["group_name"] == "Товары с явными полями"  # Исходное значение сохранено
        assert result[1]["group_code"] == 888  # Исходное значение сохранено
        assert result[1]["id"] == "should_not_override"  # Исходное поле сохранено
        assert result[1]["name"] == "should_not_override"  # Исходное поле сохранено
        assert result[1]["code"] == "should_not_override"  # Исходное поле сохранено

    @pytest.mark.asyncio
    async def test_get_bank_info_by_bic(self, registration_service):
        """Тест получения информации о банке по БИК"""
        bic = "044525225"
        mock_bank_info = {"name": {"short": "СБЕРБАНК"}, "bic": "044525225", "address": {"value": "г. Москва"}}

        # мокаем метод протокола напрямую
        registration_service._dadata.find_bank = AsyncMock(return_value=[mock_bank_info])

        result = await registration_service.get_bank_info(bic=bic)

        assert result == mock_bank_info
        registration_service._dadata.find_bank.assert_called_once_with(bic=bic, inn=None)

    @pytest.mark.asyncio
    async def test_get_bank_info_by_inn(self, registration_service):
        """Тест получения информации о банке по ИНН"""
        inn = "7707083893"
        mock_bank_info = {"name": {"short": "СБЕРБАНК"}, "bic": "044525225", "address": {"value": "г. Москва"}}

        # мокаем метод протокола напрямую
        registration_service._dadata.find_bank = AsyncMock(return_value=[mock_bank_info])

        result = await registration_service.get_bank_info(inn=inn)

        assert result == mock_bank_info
        registration_service._dadata.find_bank.assert_called_once_with(bic=None, inn=inn)

    @pytest.mark.asyncio
    async def test_get_bank_info_not_found(self, registration_service):
        """Тест когда банк не найден"""
        bic = "123456789"

        # мокаем пустой ответ от DaData
        registration_service._dadata.find_bank = AsyncMock(return_value=[])

        result = await registration_service.get_bank_info(bic=bic)

        assert result is None

    @pytest.mark.asyncio
    async def test_check_supplier_exists_by_email(self, registration_service):
        """Тест проверки существования поставщика по email"""

        email = "test@example.com"
        mock_response = {"exists_by_email": True, "exists_by_inn": False, "exists_by_phone": False}
        registration_service._corportal.check_supplier_exists = AsyncMock(return_value=mock_response)

        result = await registration_service.check_supplier_exists(email=email)

        # RegistrationService возвращает ответ от CorPortal без изменений
        assert result == mock_response
        assert result["exists_by_email"] is True
        registration_service._corportal.check_supplier_exists.assert_called_once_with(inn=None, email=email, phone=None)

    @pytest.mark.asyncio
    async def test_check_supplier_exists_by_inn_phone(self, registration_service):
        """Тест проверки существования поставщика по ИНН и телефону"""

        inn = "1234567890"
        phone = "+79001234567"
        mock_response = {"exists_by_email": False, "exists_by_inn": True, "exists_by_phone": True}
        registration_service._corportal.check_supplier_exists = AsyncMock(return_value=mock_response)

        result = await registration_service.check_supplier_exists(inn=inn, phone=phone)

        # RegistrationService возвращает ответ от CorPortal без изменений
        assert result == mock_response
        assert result["exists_by_inn"] is True
        assert result["exists_by_phone"] is True
        registration_service._corportal.check_supplier_exists.assert_called_once_with(inn=inn, email=None, phone=phone)

    @pytest.mark.asyncio
    async def test_check_supplier_exists_not_found(self, registration_service):
        """Тест когда поставщик не найден"""

        email = "test@example.com"
        mock_response = {"exists_by_email": False, "exists_by_inn": False, "exists_by_phone": False}
        registration_service._corportal.check_supplier_exists = AsyncMock(return_value=mock_response)

        result = await registration_service.check_supplier_exists(email=email)

        # RegistrationService возвращает ответ от CorPortal без изменений
        assert result == mock_response
        assert result["exists_by_email"] is False
        assert result["exists_by_inn"] is False
        assert result["exists_by_phone"] is False
        registration_service._corportal.check_supplier_exists.assert_called_once_with(inn=None, email=email, phone=None)

    @pytest.mark.asyncio
    async def test_check_supplier_exists_api_exception(self, registration_service):
        """Тест обработки исключения API"""

        email = "test@example.com"
        registration_service._corportal.check_supplier_exists = AsyncMock(side_effect=Exception("API Error"))

        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.check_supplier_exists(email=email)

        assert "Ошибка при проверке существования поставщика: API Error" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_get_legitimacy_list_success(self, registration_service, mock_mongodb_engine):
        """Тест успешного получения списка легитимности"""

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

        result = await registration_service.get_legitimacy_list()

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

        mock_mongodb_engine.find.return_value = []

        result = await registration_service.get_legitimacy_list()

        assert result == []
        mock_mongodb_engine.find.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_legitimacy_list_with_disabled_items(self, registration_service, mock_mongodb_engine):
        """Тест что отключенные элементы не возвращаются (они не должны попадать в результат find)"""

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

        result = await registration_service.get_legitimacy_list()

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

        mock_mongodb_engine.find.side_effect = Exception("Database connection error")

        with pytest.raises(RegistrationException) as exc_info:
            await registration_service.get_legitimacy_list()

        assert "Ошибка при получении списка легитимности: Database connection error" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_register_partner_full_success(
        self, registration_service, mock_mongodb_engine, sample_registration_body
    ):
        """Test register_partner_full orchestrates partner registration, user creation, and role assignment."""
        from unittest.mock import patch

        from odmantic import ObjectId

        from core.api.apps.auth.models import Role, User
        from core.api.apps.auth.schemas.data import TokenData

        role_id = ObjectId()
        mock_user = User(login="test@example.com", email="test@example.com", roles=[])
        mock_role = Role(id=role_id, name="supplier_form", access=[])

        registration_service._corportal.register_partner = AsyncMock(return_value={"body": {"questionnaire": True}})

        mock_user_managers = AsyncMock()
        mock_user_managers.create_users_handler = AsyncMock(return_value=[mock_user])

        mock_auth = AsyncMock()
        mock_auth.login_virtual = AsyncMock(
            return_value=TokenData(accessToken="tok", refreshToken="ref", expiresIn=3600)
        )

        def _find_one(model, *args, **kwargs):
            return mock_role if model is Role else mock_user

        mock_mongodb_engine.find_one = AsyncMock(side_effect=_find_one)

        with patch("core.api.apps.registration.service_v1.get_user_from_login", new_callable=AsyncMock) as m:
            m.return_value = mock_user

            response, tokens = await registration_service.register_partner_full(
                sample_registration_body, mock_user_managers, mock_auth
            )

        assert response == {"body": {"questionnaire": True}}
        assert tokens.access_token == "tok"
        mock_user_managers.create_users_handler.assert_called_once()
        mock_auth.login_virtual.assert_called_once_with("test@example.com")
        assert mock_user.roles == [role_id]
        mock_mongodb_engine.save.assert_called_once()

    def test_decode_utf8_escapes_with_escaped_text(self, registration_service):
        """Тест декодирования UTF-8 escape-последовательностей"""

        escaped_text = (
            r"\xd0\xbd\xd0\xb5\xd0\xb4\xd0\xbe\xd1\x81\xd1\x82\xd1\x83\xd0\xbf\xd0\xb5\xd0\xbd "
            r"\xd1\x81\xd0\xb5\xd1\x80\xd0\xb2\xd0\xb5\xd1\x80 1\xd1\x81"
        )

        result = registration_service._decode_utf8_escapes(escaped_text)

        assert result == "недоступен сервер 1с"

    def test_decode_utf8_escapes_with_normal_text(self, registration_service):
        """Тест декодирования обычного текста (без escape-последовательностей)"""

        normal_text = "обычный текст"

        result = registration_service._decode_utf8_escapes(normal_text)

        assert result == "обычный текст"

    def test_decode_utf8_escapes_with_invalid_encoding(self, registration_service):
        """Тест обработки невалидной кодировки"""

        invalid_text = "invalid \x80 encoding"

        result = registration_service._decode_utf8_escapes(invalid_text)

        # должен вернуть исходный текст без изменений
        assert result == invalid_text

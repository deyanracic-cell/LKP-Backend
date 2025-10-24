"""Тесты для models модуля form_supplier."""

import pytest

from core.api.apps.form_supplier.models import (
    CommercialOfferFile,
    CommercialTermsRule,
    FormSupplier,
    FormSupplierFirstStep,
    FormSupplierHistory,
    FormSupplierStatuses,
    ProviderEDO,
    StandardFormContract,
    UploadFileFormSupplierHistory,
)


class TestFormSupplierModels:
    """Тестирование models form_supplier."""

    def test_form_supplier_statuses_enum(self):
        """Тест enum статусов FormSupplier."""
        # Проверяем основные статусы
        assert FormSupplierStatuses.ACTIVE
        assert FormSupplierStatuses.SENT
        assert FormSupplierStatuses.REJECTED
        assert FormSupplierStatuses.DELETED

        # Проверяем что статусы имеют правильные значения
        assert isinstance(FormSupplierStatuses.ACTIVE.value, str)
        assert isinstance(FormSupplierStatuses.SENT.value, str)

    def test_form_supplier_statuses_can_edit(self):
        """Тест свойства can_edit для статусов."""
        # Активные формы можно редактировать
        assert FormSupplierStatuses.ACTIVE.can_edit is True

        # Отправленные формы нельзя редактировать
        assert FormSupplierStatuses.SENT.can_edit is False
        assert FormSupplierStatuses.REJECTED.can_edit is False

    def test_commercial_offer_file_model(self):
        """Тест модели CommercialOfferFile."""
        file_data = CommercialOfferFile(
            code="commercial_offer",
            title="Коммерческое предложение",
            title_template="Шаблон заголовка",
            link_template="http://example.com/template",
            required=True,
        )

        assert file_data.code == "commercial_offer"
        assert file_data.title == "Коммерческое предложение"
        assert file_data.required is True

    def test_commercial_offer_file_optional_fields(self):
        """Тест модели CommercialOfferFile с опциональными полями."""
        file_data = CommercialOfferFile(
            code="test_code",
            title="Test Title",
        )

        assert file_data.code == "test_code"
        assert file_data.title == "Test Title"
        assert file_data.title_template == ""
        assert file_data.link_template == ""
        assert file_data.required is False

    def test_standard_form_contract_model(self):
        """Тест модели StandardFormContract."""
        contract = StandardFormContract(
            title="Типовой договор поставки",
            segments=["food", "non_food"],
            link="http://example.com/contract.pdf",
        )

        assert contract.title == "Типовой договор поставки"
        assert contract.segments == ["food", "non_food"]
        assert contract.link == "http://example.com/contract.pdf"

    def test_standard_form_contract_optional_segments(self):
        """Тест модели StandardFormContract с опциональными сегментами."""
        contract = StandardFormContract(
            title="Универсальный договор",
            link="http://example.com/universal.pdf",
            segments=None,  # Явно указываем None
        )

        assert contract.title == "Универсальный договор"
        assert contract.segments is None
        assert contract.link == "http://example.com/universal.pdf"

    def test_upload_file_form_supplier_history_model(self):
        """Тест модели UploadFileFormSupplierHistory."""
        file_history = UploadFileFormSupplierHistory(
            code_file="commercial_offer",
            path_user="http://example.com/user/file.pdf",
            file_user_name="my_file.pdf",
            path_abs="http://example.com/abs/file.pdf",
            path_real="/tmp/file.pdf",  # Добавляем обязательное поле
        )

        assert file_history.code_file == "commercial_offer"
        assert file_history.path_user == "http://example.com/user/file.pdf"
        assert file_history.file_user_name == "my_file.pdf"
        assert file_history.path_abs == "http://example.com/abs/file.pdf"
        assert file_history.path_real == "/tmp/file.pdf"

    def test_provider_edo_model(self):
        """Тест модели ProviderEDO."""
        provider = ProviderEDO(
            name="Контур.Диадок",
            code="Контур.Диадок",
        )

        assert provider.name == "Контур.Диадок"
        assert provider.code == "Контур.Диадок"

    def test_commercial_terms_rule_model(self):
        """Тест модели CommercialTermsRule."""
        rule = CommercialTermsRule(
            name="deferment_of_payment",
            title="Отсрочка платежа",
            min=0,
            max=30,
            initial_value=7.0,
            typical_condition_min=7.0,
            typical_condition_max=14.0,
        )

        assert rule.name == "deferment_of_payment"
        assert rule.title == "Отсрочка платежа"
        assert rule.min == 0
        assert rule.max == 30
        assert rule.initial_value == 7.0
        assert rule.typical_condition_min == 7.0
        assert rule.typical_condition_max == 14.0

    def test_form_supplier_first_step_model(self):
        """Тест модели FormSupplierFirstStep."""
        first_step = FormSupplierFirstStep(
            ogrn="1234567890123",
            inn="1234567890",
            full_name="ООО Тестовая компания",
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

        assert first_step.ogrn == "1234567890123"
        assert first_step.inn == "1234567890"
        assert first_step.full_name == "ООО Тестовая компания"
        assert first_step.nds is True
        assert first_step.employees == []

    def test_form_supplier_model(self):
        """Тест модели FormSupplier."""
        first_step = FormSupplierFirstStep(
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

        form = FormSupplier(
            user_login="test_user",
            current_supplier=None,
            status=FormSupplierStatuses.ACTIVE.value,
            first_step=first_step,
        )

        assert form.user_login == "test_user"
        assert form.status == FormSupplierStatuses.ACTIVE.value
        assert form.first_step == first_step

    def test_form_supplier_history_model(self):
        """Тест модели FormSupplierHistory."""
        history = FormSupplierHistory(
            form_id="507f1f77bcf86cd799439011",
            status=FormSupplierStatuses.SENT.value,
            message="Форма отправлена",
        )

        assert history.form_id == "507f1f77bcf86cd799439011"
        assert history.status == FormSupplierStatuses.SENT.value
        assert history.message == "Форма отправлена"

    def test_form_supplier_history_without_message(self):
        """Тест модели FormSupplierHistory без сообщения."""
        history = FormSupplierHistory(
            form_id="507f1f77bcf86cd799439011",
            status=FormSupplierStatuses.ACTIVE.value,
        )

        assert history.form_id == "507f1f77bcf86cd799439011"
        assert history.status == FormSupplierStatuses.ACTIVE.value
        assert history.message is None

    def test_model_inheritance(self):
        """Тест наследования моделей от базовых классов."""
        from odmantic import EmbeddedModel, Model

        # Проверяем, что модели наследуются от правильных базовых классов
        assert issubclass(CommercialOfferFile, Model)
        assert issubclass(StandardFormContract, Model)
        assert issubclass(UploadFileFormSupplierHistory, Model)
        assert issubclass(ProviderEDO, Model)
        assert issubclass(CommercialTermsRule, Model)
        assert issubclass(FormSupplier, Model)
        assert issubclass(FormSupplierHistory, Model)

        # FormSupplierFirstStep должна быть EmbeddedModel
        assert issubclass(FormSupplierFirstStep, EmbeddedModel)

    def test_model_fields_types(self):
        """Тест типов полей моделей."""
        # Создаем экземпляры и проверяем типы полей
        file_data = CommercialOfferFile(code="test", title="Test")
        assert isinstance(file_data.code, str)
        assert isinstance(file_data.title, str)
        assert isinstance(file_data.required, bool)

        rule = CommercialTermsRule(
            name="test",
            title="Test",
            min=0,
            max=10,
            initial_value=5.0,
            typical_condition_min=1.0,
            typical_condition_max=9.0,
        )
        assert isinstance(rule.min, int)
        assert isinstance(rule.max, int)
        assert isinstance(rule.initial_value, float)

    def test_model_validation(self):
        """Тест валидации моделей."""
        # Тест что модели корректно валидируют обязательные поля
        with pytest.raises(Exception):  # Должна быть ошибка валидации
            CommercialOfferFile()  # Без обязательных полей

        with pytest.raises(Exception):  # Должна быть ошибка валидации
            FormSupplierHistory()  # Без обязательных полей

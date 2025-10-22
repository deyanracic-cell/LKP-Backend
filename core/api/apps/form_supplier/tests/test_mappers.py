"""Тесты для mappers модуля form_supplier."""

from core.api.apps.form_supplier.entities import (
    CommercialOfferTypes,
    ConditionsOfSendingGoods,
    Contacts,
    FreeDeliverySupplier,
    MethodOfSendingGoods,
    OrganizationsStatusTrademark,
    OrganizationsTypes,
    TaxSystemsCargo,
    TempModesCargo,
    TransferOfOwnership,
)
from core.api.apps.form_supplier.mappers import (
    commercial_offer_types_to_result,
    conditions_sending_to_result,
    contacts_to_result,
    free_delivery_to_result,
    method_sending_to_result,
    organization_status_trademark_to_result,
    organizations_types_to_result,
    tax_systems_to_result,
    temp_modes_to_result,
    transfer_of_ownership_to_result,
)


class TestFormSupplierMappers:
    """Тестирование mappers form_supplier."""

    def test_organizations_types_to_result(self):
        """Тест маппера типов организаций."""
        result = organizations_types_to_result(OrganizationsTypes.LEGAL)

        assert hasattr(result, "value")
        assert hasattr(result, "label")
        assert hasattr(result, "code")
        assert result.value == OrganizationsTypes.LEGAL.value

    def test_organization_status_trademark_to_result(self):
        """Тест маппера статусов организаций относительно торговой марки."""
        result = organization_status_trademark_to_result(OrganizationsStatusTrademark.PRODUCER)

        assert hasattr(result, "value")
        assert hasattr(result, "label")
        assert hasattr(result, "typical_condition")
        assert result.value == OrganizationsStatusTrademark.PRODUCER.value

    def test_commercial_offer_types_to_result(self):
        """Тест маппера типов коммерческих предложений."""
        result = commercial_offer_types_to_result(CommercialOfferTypes.ONE)

        assert hasattr(result, "value")
        assert hasattr(result, "label")
        assert hasattr(result, "typical_condition")
        assert result.value == CommercialOfferTypes.ONE.value

    def test_method_sending_to_result(self):
        """Тест маппера способов отправки грузов."""
        result = method_sending_to_result(MethodOfSendingGoods.PICKUP)

        assert hasattr(result, "value")
        assert hasattr(result, "label")
        assert hasattr(result, "typical_condition")
        assert result.value == MethodOfSendingGoods.PICKUP.value

    def test_conditions_sending_to_result(self):
        """Тест маппера условий отправки грузов."""
        result = conditions_sending_to_result(ConditionsOfSendingGoods.SUPPLIER_BY_BILL)

        assert hasattr(result, "value")
        assert hasattr(result, "label")
        assert hasattr(result, "typical_condition")
        assert result.value == ConditionsOfSendingGoods.SUPPLIER_BY_BILL.value

    def test_free_delivery_to_result(self):
        """Тест маппера бесплатной доставки."""
        result = free_delivery_to_result(FreeDeliverySupplier.WAREHOUSE)

        assert hasattr(result, "value")
        assert hasattr(result, "label")
        assert result.value == FreeDeliverySupplier.WAREHOUSE.value

    def test_temp_modes_to_result(self):
        """Тест маппера температурных режимов."""
        result = temp_modes_to_result(TempModesCargo.NONE)

        assert hasattr(result, "value")
        assert hasattr(result, "label")
        assert result.value == TempModesCargo.NONE.value

    def test_tax_systems_to_result(self):
        """Тест маппера систем налогообложения."""
        result = tax_systems_to_result(TaxSystemsCargo.USN)

        assert hasattr(result, "value")
        assert hasattr(result, "label")
        assert hasattr(result, "payer_VAT")  # Правильное имя поля
        assert result.value == TaxSystemsCargo.USN.value

    def test_contacts_to_result(self):
        """Тест маппера контактов."""
        result = contacts_to_result(Contacts.manager)

        assert hasattr(result, "value")
        assert hasattr(result, "id")  # Правильное поле
        assert hasattr(result, "required")
        assert result.id == Contacts.manager.value

    def test_transfer_of_ownership_to_result(self):
        """Тест маппера перехода права собственности."""
        result = transfer_of_ownership_to_result(TransferOfOwnership.acceptanceWarehouse)

        assert hasattr(result, "value")
        assert hasattr(result, "label")
        assert hasattr(result, "typical_condition")
        assert result.value == TransferOfOwnership.acceptanceWarehouse.value

    def test_all_organization_types_mapping(self):
        """Тест маппинга всех типов организаций."""
        for org_type in OrganizationsTypes:
            result = organizations_types_to_result(org_type)
            assert result.value == org_type.value
            assert isinstance(result.label, str)
            assert isinstance(result.code, str)

    def test_all_commercial_offer_types_mapping(self):
        """Тест маппинга всех типов коммерческих предложений."""
        for offer_type in CommercialOfferTypes:
            result = commercial_offer_types_to_result(offer_type)
            assert result.value == offer_type.value
            assert isinstance(result.label, str)
            assert isinstance(result.typical_condition, bool)

    def test_all_method_sending_mapping(self):
        """Тест маппинга всех способов отправки грузов."""
        for method in MethodOfSendingGoods:
            result = method_sending_to_result(method)
            assert result.value == method.value
            assert isinstance(result.label, str)
            assert isinstance(result.typical_condition, bool)

    def test_all_conditions_sending_mapping(self):
        """Тест маппинга всех условий отправки грузов."""
        for condition in ConditionsOfSendingGoods:
            result = conditions_sending_to_result(condition)
            assert result.value == condition.value
            assert isinstance(result.label, str)
            assert isinstance(result.typical_condition, bool)

    def test_all_free_delivery_mapping(self):
        """Тест маппинга всех вариантов бесплатной доставки."""
        for delivery in FreeDeliverySupplier:
            result = free_delivery_to_result(delivery)
            assert result.value == delivery.value
            assert isinstance(result.label, str)

    def test_all_temp_modes_mapping(self):
        """Тест маппинга всех температурных режимов."""
        for temp_mode in TempModesCargo:
            result = temp_modes_to_result(temp_mode)
            assert result.value == temp_mode.value
            assert isinstance(result.label, str)

    def test_all_tax_systems_mapping(self):
        """Тест маппинга всех систем налогообложения."""
        for tax_system in TaxSystemsCargo:
            result = tax_systems_to_result(tax_system)
            assert result.value == tax_system.value
            assert isinstance(result.label, str)
            # FIXME-004: Поле payer_VAT может быть None, проверяем его наличие
            assert hasattr(result, "payer_VAT")

    def test_all_contacts_mapping(self):
        """Тест маппинга всех контактов."""
        for contact in Contacts:
            result = contacts_to_result(contact)
            assert result.id == contact.value  # id содержит значение enum
            assert isinstance(result.value, str)  # value содержит читаемое название
            assert isinstance(result.required, bool)

    def test_all_transfer_ownership_mapping(self):
        """Тест маппинга всех способов перехода права собственности."""
        for transfer in TransferOfOwnership:
            result = transfer_of_ownership_to_result(transfer)
            assert result.value == transfer.value
            assert isinstance(result.label, str)
            assert isinstance(result.typical_condition, bool)

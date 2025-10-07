"""Тесты для entities модуля form_supplier."""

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


class TestFormSupplierEntities:
    """Тестирование entities form_supplier."""

    def test_organizations_types_enum(self):
        """Тест enum типов организаций."""
        # Проверяем, что все значения присутствуют
        assert OrganizationsTypes.LEGAL
        assert OrganizationsTypes.INDIVIDUAL
        assert OrganizationsTypes.FARMING
        assert OrganizationsTypes.PERSON

        # Проверяем значения
        assert isinstance(OrganizationsTypes.LEGAL.value, str)
        assert isinstance(OrganizationsTypes.INDIVIDUAL.value, str)
        assert isinstance(OrganizationsTypes.FARMING.value, str)
        assert isinstance(OrganizationsTypes.PERSON.value, str)

    def test_organizations_status_trademark_enum(self):
        """Тест enum статусов организаций относительно торговой марки."""
        # Проверяем, что все значения присутствуют
        assert OrganizationsStatusTrademark.PRODUCER
        assert OrganizationsStatusTrademark.DISTRIBUTOR

        # Проверяем значения
        for status in OrganizationsStatusTrademark:
            assert isinstance(status.value, str)

    def test_commercial_offer_types_enum(self):
        """Тест enum типов коммерческих предложений."""
        # Проверяем, что все значения присутствуют
        assert CommercialOfferTypes.ONE
        assert CommercialOfferTypes.LONG

        # Проверяем значения
        for offer_type in CommercialOfferTypes:
            assert isinstance(offer_type.value, str)

    def test_method_of_sending_goods_enum(self):
        """Тест enum способов отправки грузов."""
        # Проверяем, что все значения присутствуют
        assert MethodOfSendingGoods.PICKUP
        assert MethodOfSendingGoods.TRANSPORT_COMPANY
        assert MethodOfSendingGoods.TRANSPORT
        assert MethodOfSendingGoods.WAREHOUSE

        # Проверяем значения
        for method in MethodOfSendingGoods:
            assert isinstance(method.value, str)

    def test_conditions_of_sending_goods_enum(self):
        """Тест enum условий отправки грузов."""
        # Проверяем, что все значения присутствуют
        assert ConditionsOfSendingGoods.SUPPLIER_BY_BILL
        assert ConditionsOfSendingGoods.SUPPLIER_BY
        assert ConditionsOfSendingGoods.SUPPLIER_BILL
        assert ConditionsOfSendingGoods.BUYER_BY_BILL

        # Проверяем значения
        for condition in ConditionsOfSendingGoods:
            assert isinstance(condition.value, str)

    def test_free_delivery_supplier_enum(self):
        """Тест enum бесплатной доставки поставщика."""
        # Проверяем, что все значения присутствуют
        assert FreeDeliverySupplier.TRANSPORT_COMPANY
        assert FreeDeliverySupplier.DESTINATION
        assert FreeDeliverySupplier.WAREHOUSE
        assert FreeDeliverySupplier.PICKUP

        # Проверяем значения
        for delivery in FreeDeliverySupplier:
            assert isinstance(delivery.value, int)

    def test_temp_modes_cargo_enum(self):
        """Тест enum температурных режимов грузов."""
        # Проверяем, что все значения присутствуют
        assert TempModesCargo.NONE
        assert TempModesCargo.MINUS_18
        assert TempModesCargo.PLUS_2
        assert TempModesCargo.PLUS_12
        assert TempModesCargo.ANOTHER

        # Проверяем значения
        for temp_mode in TempModesCargo:
            assert isinstance(temp_mode.value, int)

    def test_tax_systems_cargo_enum(self):
        """Тест enum систем налогообложения грузов."""
        # Проверяем, что все значения присутствуют
        assert TaxSystemsCargo.OSN
        assert TaxSystemsCargo.USN
        assert TaxSystemsCargo.PATENT
        assert TaxSystemsCargo.ENVD
        assert TaxSystemsCargo.ESHN

        # Проверяем значения
        for tax_system in TaxSystemsCargo:
            assert isinstance(tax_system.value, str)

    def test_contacts_enum(self):
        """Тест enum контактов."""
        # Проверяем, что все значения присутствуют
        assert Contacts.manager
        assert Contacts.accountant
        assert Contacts.salesDepartment
        assert Contacts.commercialDirector
        assert Contacts.recAccountant
        assert Contacts.accountDevManager

        # Проверяем значения
        for contact in Contacts:
            assert isinstance(contact.value, str)

    def test_transfer_of_ownership_enum(self):
        """Тест enum перехода права собственности."""
        # Проверяем, что все значения присутствуют
        assert TransferOfOwnership.acceptanceWarehouse
        assert TransferOfOwnership.shipmentToTC

        # Проверяем значения
        for transfer in TransferOfOwnership:
            assert isinstance(transfer.value, str)

    def test_enum_uniqueness(self):
        """Тест уникальности значений в enum."""
        # Проверяем, что все значения в каждом enum уникальны
        org_types_values = [item.value for item in OrganizationsTypes]
        assert len(org_types_values) == len(set(org_types_values))

        status_values = [item.value for item in OrganizationsStatusTrademark]
        assert len(status_values) == len(set(status_values))

        offer_values = [item.value for item in CommercialOfferTypes]
        assert len(offer_values) == len(set(offer_values))

        method_values = [item.value for item in MethodOfSendingGoods]
        assert len(method_values) == len(set(method_values))

        condition_values = [item.value for item in ConditionsOfSendingGoods]
        assert len(condition_values) == len(set(condition_values))

        delivery_values = [item.value for item in FreeDeliverySupplier]
        assert len(delivery_values) == len(set(delivery_values))

        temp_values = [item.value for item in TempModesCargo]
        assert len(temp_values) == len(set(temp_values))

        tax_values = [item.value for item in TaxSystemsCargo]
        assert len(tax_values) == len(set(tax_values))

        contact_values = [item.value for item in Contacts]
        assert len(contact_values) == len(set(contact_values))

        transfer_values = [item.value for item in TransferOfOwnership]
        assert len(transfer_values) == len(set(transfer_values))

    def test_enum_iteration(self):
        """Тест итерации по enum."""
        # Проверяем, что можно итерироваться по всем enum
        for org_type in OrganizationsTypes:
            assert hasattr(org_type, "value")
            assert hasattr(org_type, "name")

        for status in OrganizationsStatusTrademark:
            assert hasattr(status, "value")
            assert hasattr(status, "name")

        for offer_type in CommercialOfferTypes:
            assert hasattr(offer_type, "value")
            assert hasattr(offer_type, "name")

        for method in MethodOfSendingGoods:
            assert hasattr(method, "value")
            assert hasattr(method, "name")

        for condition in ConditionsOfSendingGoods:
            assert hasattr(condition, "value")
            assert hasattr(condition, "name")

        for delivery in FreeDeliverySupplier:
            assert hasattr(delivery, "value")
            assert hasattr(delivery, "name")

        for temp_mode in TempModesCargo:
            assert hasattr(temp_mode, "value")
            assert hasattr(temp_mode, "name")

        for tax_system in TaxSystemsCargo:
            assert hasattr(tax_system, "value")
            assert hasattr(tax_system, "name")

        for contact in Contacts:
            assert hasattr(contact, "value")
            assert hasattr(contact, "name")

        for transfer in TransferOfOwnership:
            assert hasattr(transfer, "value")
            assert hasattr(transfer, "name")

    def test_enum_string_representation(self):
        """Тест строкового представления enum."""
        # Проверяем, что enum имеют корректное строковое представление
        for org_type in OrganizationsTypes:
            str_repr = str(org_type)
            assert org_type.name in str_repr

        for status in OrganizationsStatusTrademark:
            str_repr = str(status)
            assert status.name in str_repr

        for offer_type in CommercialOfferTypes:
            str_repr = str(offer_type)
            assert offer_type.name in str_repr

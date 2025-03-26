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
from core.api.apps.form_supplier.schemas.data import (
    ContactData,
    FreeDeliveryData,
    OrganizationTypeData,
    TaxSystemData,
    TempModeData,
    ValueLabelData,
)


def organizations_types_to_result(key) -> OrganizationTypeData:
    match key:
        case OrganizationsTypes.LEGAL:
            return OrganizationTypeData(value=key.value, label="Юридическое лицо", code="LEGAL")
        case OrganizationsTypes.INDIVIDUAL:
            return OrganizationTypeData(value=key.value, label="Индивидуальный предприниматель", code="INDIVIDUAL")
        case OrganizationsTypes.FARMING:
            return OrganizationTypeData(value=key.value, label="Крестьянско-фермерское хозяйство", code="FARMING")
        case OrganizationsTypes.PERSON:
            return OrganizationTypeData(value=key.value, label="Частное лицо", code="PERSON")


def organization_status_trademark_to_result(key) -> ValueLabelData:
    match key:
        case OrganizationsStatusTrademark.PRODUCER:
            return ValueLabelData(value=key.value, label="Производитель")
        case OrganizationsStatusTrademark.DISTRIBUTOR:
            return ValueLabelData(value=key.value, label="Дистрибьютор")


def commercial_offer_types_to_result(key) -> ValueLabelData:
    match key:
        case CommercialOfferTypes.ONE:
            return ValueLabelData(value=key.value, label="Разовые / эпизодические поставки")
        case CommercialOfferTypes.LONG:
            return ValueLabelData(value=key.value, label="Долгосрочные отношения")


def method_sending_to_result(key) -> ValueLabelData:
    match key:
        case MethodOfSendingGoods.PICKUP:
            return ValueLabelData(value=key.value, label="Самовывозом Покупателя", typical_condition=False)
        case MethodOfSendingGoods.TRANSPORT_COMPANY:
            return ValueLabelData(value=key.value, label="Через транспортную компанию", typical_condition=True)
        case MethodOfSendingGoods.TRANSPORT:
            return ValueLabelData(value=key.value, label="Сам своим автотранспортом", typical_condition=True)
        case MethodOfSendingGoods.WAREHOUSE:
            return ValueLabelData(value=key.value, label="Используя РЦ", typical_condition=True)


def conditions_sending_to_result(key) -> ValueLabelData:
    match key:
        case ConditionsOfSendingGoods.SUPPLIER_BY_BILL:
            return ValueLabelData(value=key.value, label="Силами и за счет Поставщика", typical_condition=True)
        case ConditionsOfSendingGoods.SUPPLIER_BY:
            return ValueLabelData(
                value=key.value, label="Силами Поставщика, но за счет Покупателя", typical_condition=False
            )
        case ConditionsOfSendingGoods.SUPPLIER_BILL:
            return ValueLabelData(
                value=key.value, label="Силами Покупателя, но за счет Поставщика", typical_condition=False
            )
        case ConditionsOfSendingGoods.BUYER_BY_BILL:
            return ValueLabelData(value=key.value, label="Силами и за счет Покупателя", typical_condition=True)


def free_delivery_to_result(key) -> FreeDeliveryData:
    match key:
        case FreeDeliverySupplier.TRANSPORT_COMPANY:
            return FreeDeliveryData(
                value=key.value,
                label="До транспортной компании, выбранной Покупателем",
                needCity=True,
                typical_condition=False,
            )
        case FreeDeliverySupplier.DESTINATION:
            return FreeDeliveryData(
                value=key.value,
                label="До пункта назначения, выбранного Покупателем",
                needCity=False,
                typical_condition=True,
            )
        case FreeDeliverySupplier.WAREHOUSE:
            return FreeDeliveryData(
                value=key.value, label="До склада Покупателя", needCity=False, typical_condition=True
            )
        case FreeDeliverySupplier.PICKUP:
            return FreeDeliveryData(value=key.value, label="Самовывоз", needCity=False, typical_condition=False)


def temp_modes_to_result(key) -> TempModeData:
    match key:
        case TempModesCargo.NONE:
            return TempModeData(value=key.value, label="Товар нережимный", needDetail=False, typical_condition=True)
        case TempModesCargo.MINUS_18:
            return TempModeData(value=key.value, label="-18C", needDetail=False, typical_condition=True)
        case TempModesCargo.PLUS_2:
            return TempModeData(value=key.value, label="+2C - +5C", needDetail=False, typical_condition=True)
        case TempModesCargo.PLUS_12:
            return TempModeData(value=key.value, label="+12C - +18C", needDetail=False, typical_condition=True)
        case TempModesCargo.ANOTHER:
            return TempModeData(value=key.value, label="Другой режим..", needDetail=True, typical_condition=False)


def tax_systems_to_result(key) -> TaxSystemData:
    match key:
        case TaxSystemsCargo.OSN:
            return TaxSystemData(value=key.value, label="ОСН — общая система налогообложения", payerVAT=True)
        case TaxSystemsCargo.USN:
            return TaxSystemData(value=key.value, label="УСН — упрощенная система налогообложения", payerVAT=None)
        case TaxSystemsCargo.PATENT:
            return TaxSystemData(value=key.value, label="ПАТЕНТ — патентная система налогообложения", payerVAT=False)
        case TaxSystemsCargo.ENVD:
            return TaxSystemData(
                value=key.value,
                label="ЕНВД — вмененная система налогообложения или единый налог на вмененный доход",
                payerVAT=False,
            )
        case TaxSystemsCargo.ESHN:
            return TaxSystemData(value=key.value, label="ЕСХН — единый сельскохозяйственный налог", payerVAT=True)


def contacts_to_result(key) -> ContactData:
    match key:
        case Contacts.manager:
            return ContactData(id=key.value, value="Руководитель", required=True)
        case Contacts.accountant:
            return ContactData(id=key.value, value="Главный бухгалтер", required=True)
        case Contacts.salesDepartment:
            return ContactData(id=key.value, value="Начальник отдела продаж", required=False)
        case Contacts.commercialDirector:
            return ContactData(id=key.value, value="Коммерческий директор", required=False)
        case Contacts.recAccountant:
            return ContactData(id=key.value, value="Бухгалтер по сверкам", required=False)
        case Contacts.accountDevManager:
            return ContactData(id=key.value, value="Менеджер по развитию ключевых клиентов", required=False)


def transfer_of_ownership_to_result(key) -> ValueLabelData:
    match key:
        case TransferOfOwnership.acceptanceWarehouse:
            return ValueLabelData(
                value=key.value, label="С момента приемки на складе Покупателя", typical_condition=True
            )
        case TransferOfOwnership.shipmentToTC:
            return ValueLabelData(
                value=key.value,
                label="С момента отгрузки на транспортную компанию, выбранную Покупателем",
                typical_condition=False,
            )

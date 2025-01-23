import enum


class OrganizationsTypes(enum.Enum):
    LEGAL = "Юридическое лицо"
    INDIVIDUAL = "Индивидуальный предприниматель"
    FARMING = "Крестьянско-фермерское хозяйство"
    PERSON = "Частное лицо"


class OrganizationsStatusTrademark(enum.Enum):
    PRODUCER = "Производитель"
    DISTRIBUTOR = "Дистрибьютор"


class CommercialOfferTypes(enum.Enum):
    ONE = "Разовые / эпизодические поставки"
    LONG = "Долгосрочные отношения"


class MethodOfSendingGoods(enum.Enum):
    PICKUP = "Самовывозом Покупателя"
    TRANSPORT_COMPANY = "Через транспортную компанию"
    TRANSPORT = "Сам своим автотранспортом"
    WAREHOUSE = "Используя РЦ"


class ConditionsOfSendingGoods(enum.Enum):
    SUPPLIER_BY_BILL = "Силами и за счет Поставщика"
    SUPPLIER_BY = "Силами Поставщика, но за счет Покупателя"
    SUPPLIER_BILL = "Силами Покупателя, но за счет Поставщика"
    BUYER_BY_BILL = "Силами и за счет Покупателя"


class FreeDeliverySupplier(enum.Enum):
    TRANSPORT_COMPANY = 1
    DESTINATION = 2
    WAREHOUSE = 3
    PICKUP = 4


class TempModesCargo(enum.Enum):
    NONE = 1
    MINUS_18 = 2
    PLUS_2 = 3
    PLUS_12 = 4
    ANOTHER = 5


class TaxSystemsCargo(enum.Enum):
    OSN = "ОСН"
    USN = "УСН"
    PATENT = "ПАТЕНТ"
    ENVD = "ЕНВД"
    ESHN = "ЕСХН"


class Contacts(enum.Enum):
    manager = "manager"
    accountant = "accountant"
    salesDepartment = "salesDepartment"
    commercialDirector = "commercialDirector"
    recAccountant = "recAccountant"
    accountDevManager = "accountDevManager"


class TransferOfOwnership(enum.Enum):
    acceptanceWarehouse = "С момента приемки на складе Покупателя"
    shipmentToTC = "С момента отгрузки на транспортную компанию, выбранную Покупателем"

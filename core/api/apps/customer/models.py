"""
Модели для нормализованных данных контрагентов (Customer).

Данный модуль содержит модель Customer, которая служит централизованным
справочником всех поставщиков/контрагентов в системе.
"""

from typing import Optional

from odmantic import Field, Model


class Customer(Model):
    """
    Модель контрагента (поставщика).

    Служит единым источником истины для данных о поставщиках/контрагентах
    вместо денормализованных словарей, разбросанных по User.suppliers.

    Attributes
    ----------
    code : str
        Уникальный код контрагента из системы 1С (ранее supplier_code или id)
    name : str
        Наименование контрагента/поставщика
    inn : Optional[str]
        ИНН (идентификационный номер налогоплательщика)
    kpp : Optional[str]
        КПП (код причины постановки на учет)
    address : Optional[str]
        Юридический адрес
    """

    code: str = Field(primary_field=True, description="Уникальный код контрагента из 1С")
    name: str = Field(description="Наименование контрагента")
    inn: Optional[str] = Field(default=None, description="ИНН")
    kpp: Optional[str] = Field(default=None, description="КПП")
    address: Optional[str] = Field(default=None, description="Юридический адрес")

    model_config = {
        "collection": "customer",
    }

"""
Модели для нормализованных данных контрагентов (Customer).

Данный модуль содержит модель Customer, которая служит централизованным
справочником всех поставщиков/контрагентов в системе.
"""

from typing import Optional

from odmantic import Field, Model


class Customer(Model):
    """Модель контрагента (поставщика)."""

    code: str = Field(description="Уникальный код контрагента из 1С")
    name: str = Field(description="Наименование контрагента")
    inn: Optional[str] = Field(default=None, description="ИНН")
    kpp: Optional[str] = Field(default=None, description="КПП")
    address: Optional[str] = Field(default=None, description="Юридический адрес")
    main_user_id: Optional[str] = Field(default=None, description="Ответственный (главный пользователь)")

    model_config = {
        "collection": "customer",
    }

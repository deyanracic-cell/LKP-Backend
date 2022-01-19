from enum import Enum
from typing import Optional
from odmantic import Model, Field

role_codes = {
    349650: "Контрагенты (недопоставка)",
    349651: "Контрагенты (изменение цен прайс-листов)",
    1565304: "Контрагенты (диспетчер документов)",
    758687: "Контрагенты (формирование номенклатуры)",
    758692: "Контрагенты (ассортиментная матрица)",
    775424: "Контрагенты мерчендайзер",
    758688: "Контрагенты (промоакции)",
    2797583: "Контрагенты (Аутсорсинг)"
}


class Supplier(Model):
    counterparty_code: int = Field(primary_field=True)
    value: Optional[str] = None


class AccessGroup(Model):
    service: int = Field(primary_field=True)
    name: Optional[str] = None


class AccessGroupOperation(Model):
    type: str
    access_group: str
    processing: Optional[str] = False

from typing import Optional

from odmantic import Model

from core.base.schemas.odm.core import BaseModelSchemaODM


class SuppliersReqScheme(BaseModelSchemaODM):
    counterparty_code: int
    full_name: str
    email: str
    password: str
    upload_to_1c: bool = False
    transaction_type: str




from typing import Optional

from odmantic import Model, Field


class Supplier(Model):
    counterparty_code: int = Field(primary_field=True)
    value: Optional[str] = None
    upload_to_1c: Optional[bool] = False


class User1CRole(Model):
    service: int = Field(primary_field=True)
    name: Optional[str] = None

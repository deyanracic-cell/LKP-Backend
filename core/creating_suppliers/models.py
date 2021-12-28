from typing import Optional

from odmantic import Model, Field


class Supplier(Model):
    counterparty_code: int = Field(primary_field=True)
    value: str
    upload_to_1c: Optional[bool] = False


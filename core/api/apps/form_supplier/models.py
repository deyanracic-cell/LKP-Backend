from typing import Optional

from odmantic import Field, Model


class CommercialOfferFile(Model):
    """
    Модель списка файлов коммерческого предложения
    """
    code: str = Field(primary_field=True)
    title: str
    title_template: str
    link_template: str
    required: Optional[bool] = False


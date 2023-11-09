from typing import Optional

from odmantic import Field, Model


class CommercialOfferFile(Model):
    """
    Модель списка файлов коммерческого предложения
    """
    code: str
    title: str
    title_template: Optional[str] = ''
    link_template: Optional[str] = ''
    required: Optional[bool] = False


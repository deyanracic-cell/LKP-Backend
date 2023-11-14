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


class UploadFileFormSupplierHistory(Model):
    """
    Модель списка файлов сохраненных пользователем в анкете
    """
    code_file: str
    form_id: str
    path_user: str
    path_abs: str
    path_real: str
    user_id: str
    supplier_id: Optional[str]


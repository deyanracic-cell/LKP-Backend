from typing import Any, Dict, List, Optional

from odmantic import Field, Model


class Documents(Model):
    """
    Модель документов для публикации
    """

    id: str = Field(primary_field=True)
    code: str
    # name: str
    background: str = ""
    title: str
    enabled: Optional[bool] = True
    innerHTML: str = ""
    file_path: Optional[str] = ""
    attachments: Optional[List[Dict[str, Any]]] = []


class DocumentCodeMapping(Model):
    """
    Модель маппинга кодов документов между веб-системой и СЭД
    """

    document_name: str = Field(description="Название документа")
    web_code: int = Field(description="Код документа в веб-системе (Corportal code)")
    sed_code: int = Field(description="Код документа в СЭД системе")
    organization_type: str = Field(description="Тип организации: LEGAL, INDIVIDUAL, FARMING, PERSON")

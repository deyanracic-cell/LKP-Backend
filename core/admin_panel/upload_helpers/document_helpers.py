"""
Модуль для обработки загрузки документов
"""

from typing import Optional, Tuple

from fastapi import Request

from core.admin_panel.upload_helpers.enums import SourceType
from core.admin_panel.upload_helpers.upload_files_helper import BaseFileUploadHandler


class DocumentFileUploadHandler(BaseFileUploadHandler):
    """Класс для обработки загрузки документов"""

    def __init__(
        self,
        request: Request,
        entity_type: Optional[str] = SourceType.DOCUMENT.value,
    ):
        super().__init__(request, entity_type)

    def _determine_entity_info(
        self, entity_id: Optional[str], entity_type: Optional[str], variable_name: Optional[str]
    ) -> Tuple[str, str]:
        """
        Определяет фактические ID и тип сущности
        """
        actual_entity_id = entity_id or variable_name
        actual_entity_type = SourceType.DOCUMENT
        return actual_entity_id, actual_entity_type

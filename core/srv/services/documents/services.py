"""
Document code mapping сервис для конвертации между web и SED документами
"""

import abc
import dataclasses
from typing import Optional

from core.api.apps.documents.models import DocumentCodeMapping
from core.srv.db.mongodb import engine
from core.srv.services.core.services import BaseService


@dataclasses.dataclass
class AbstractDocumentCodeMappingService(abc.ABC):
    """Абстрактный сервис для конвертации между web и SED документами"""

    @abc.abstractmethod
    async def get_sed_code(self, web_code: int, organization_type: str) -> Optional[int]:
        """Получить SED код по web коду и типу организации"""
        pass


@dataclasses.dataclass
class DocumentCodeMappingService(BaseService, AbstractDocumentCodeMappingService):
    """Сервис для конвертации между web и SED документами"""

    async def get_sed_code(self, web_code: int, organization_type: str) -> Optional[int]:
        """
        Получить SED системный код по web системному коду и типу организации

        Args:
            web_code: Код используемый в web системе (corportal code)
            organization_type: Тип организации (LEGAL, INDIVIDUAL, FARMING, PERSON)

        Returns:
            SED системный код или None если не найден
        """
        try:
            mapping = await engine.find_one(
                DocumentCodeMapping, {"web_code": web_code, "organization_type": organization_type}
            )
            return mapping.sed_code if mapping else None
        except Exception as e:
            self.app_logger.logger.error(
                f"Ошибка получения SED кода для web_code={web_code}, org_type={organization_type}: {e}"
            )
            return None

    async def map_file_codes_for_sed(self, file_list: list, organization_type: str) -> list:
        """
        Маппинг кодов файлов из web системы в SED систему для списка файлов

        Args:
            file_list: Список UploadFileFormSupplierHistory объектов
            organization_type: Тип организации (LEGAL, INDIVIDUAL, FARMING, PERSON)

        Returns:
            Список файлов с маппингом кодов SED
        """
        try:
            mapped_files = []
            for file_item in file_list:
                # Получить оригинальный web код
                original_code = int(file_item.code_file) if file_item.code_file.isdigit() else None

                if original_code is not None:
                    # Получить SED код для этого web кода и типа организации
                    sed_code = await self.get_sed_code(original_code, organization_type)

                    if sed_code is not None:
                        # Создать копию с маппинг кодом
                        file_copy = file_item.copy()
                        file_copy.code_file = str(sed_code)
                        mapped_files.append(file_copy)

                        self.app_logger.logger.info(
                            f"Маппинг файла: {original_code} -> {sed_code} для org_type={organization_type}"
                        )
                    else:
                        # Оставить оригинальный код если нет маппинга
                        mapped_files.append(file_item)
                        self.app_logger.logger.warning(
                            f"Не найден маппинг SED для web_code={original_code}, org_type={organization_type}"
                        )
                else:
                    # Оставить оригинальный код если код не числовой
                    mapped_files.append(file_item)

            return mapped_files
        except Exception as e:
            self.app_logger.logger.error(f"Ошибка маппинга кодов файлов для org_type={organization_type}: {e}")
            return file_list

from abc import ABC, abstractmethod
from typing import Optional

from loguru import logger
from odmantic import ObjectId

from core.admin_panel.upload_helpers.enums import SourceType
from core.api.apps.banners.models import Banner
from core.api.apps.documents.models import Documents
from core.api.apps.form_supplier.models import CommercialOfferFile, StandardFormContract
from core.api.apps.instructions.models import Instructions
from core.srv.db.mongodb import engine


class FileHandlerInterface(ABC):
    """Интерфейс обработчика загрузки файлов для определенного типа сущности"""

    @abstractmethod
    async def update_entity(self, entity_id: str, file_url: str) -> bool:
        """Обновляет путь к файлу в сущности и возвращает статус операции"""
        pass

    @abstractmethod
    def validate_file_type(self, file_type: str) -> bool:
        """Проверяет соответствие типа файла типу сущности"""
        pass


class BaseFileHandler(FileHandlerInterface):
    """Базовый класс обработчика загрузки файлов"""

    def __init__(self, source_type: str):
        """
        Инициализация базового обработчика

        Args:
            source_type: Тип сущности
        """
        self.source_type = source_type

    def validate_file_type(self, file_type: str) -> bool:
        """
        Проверяет соответствие типа файла типу сущности

        Args:
            file_type: Тип файла

        Returns:
            bool: True если тип файла соответствует типу сущности
        """
        allowed_file_types = SourceType.get_allowed_file_types()

        # Если тип в списке, проверяем допустимость типа файла
        if self.source_type in allowed_file_types:
            allowed_types = allowed_file_types[self.source_type]
            is_valid = file_type in allowed_types

            if not is_valid:
                logger.warning(
                    f"[UPLOAD] Тип файла '{file_type}' не допустим для сущности '{self.source_type}'. "
                    f"Разрешены: {', '.join(allowed_types)}"
                )
            return is_valid

        # Если тип не в списке, разрешаем любой тип файла
        logger.debug(f"[UPLOAD] Тип сущности '{self.source_type}' не в списке, разрешены любые файлы")
        return True


class InstructionFileHandler(BaseFileHandler):
    """Обработчик загрузки файлов инструкций"""

    def __init__(self):
        super().__init__(SourceType.INSTRUCTION)

    async def update_entity(self, entity_id: str, file_url: str) -> bool:
        """
        Обновляет путь к файлу инструкции

        Args:
            entity_id: ID инструкции
            file_url: URL загруженного файла

        Returns:
            bool: True если инструкция была обновлена, иначе False
        """
        try:
            result = await engine.find_one(Instructions, Instructions.id == entity_id)
            if result:
                result.path = file_url
                await engine.save(result)
                logger.success(f"[UPLOAD] Обновлена инструкция {entity_id}: path={file_url}")
                return True
            logger.warning(f"[UPLOAD] Инструкция {entity_id} не найдена")
            return False
        except Exception as e:
            logger.error(f"[UPLOAD] Ошибка при обновлении инструкции {entity_id}: {str(e)}")
            return False


class DocumentFileHandler(BaseFileHandler):
    """Обработчик загрузки файлов документов"""

    def __init__(self):
        super().__init__(SourceType.DOCUMENT)

    async def update_entity(self, entity_id: str, file_url: str) -> bool:
        """
        Обновляет путь к файлу документа

        Args:
            entity_id: ID документа
            file_url: URL загруженного файла

        Returns:
            bool: True если документ был обновлен, иначе False
        """
        try:
            result = await engine.find_one(Documents, Documents.id == entity_id)
            if result:
                result.file_path = file_url
                await engine.save(result)
                logger.success(f"[UPLOAD] Обновлен документ {entity_id}: file_path={file_url}")
                return True
            logger.warning(f"[UPLOAD] Документ {entity_id} не найден")
            return False
        except Exception as e:
            logger.error(f"[UPLOAD] Ошибка при обновлении документа {entity_id}: {str(e)}")
            return False


class CommercialOfferFileHandler(BaseFileHandler):
    """Обработчик загрузки файлов коммерческих предложений"""

    def __init__(self):
        super().__init__(SourceType.COMMERCIAL_OFFER)

    async def update_entity(self, entity_id: str, file_url: str) -> bool:
        """
        Обновляет путь к файлу коммерческого предложения

        Args:
            entity_id: ID коммерческого предложения
            file_url: URL загруженного файла

        Returns:
            bool: True если коммерческое предложение было обновлено, иначе False
        """
        try:
            obj_id = ObjectId(entity_id)
            result = await engine.find_one(CommercialOfferFile, CommercialOfferFile.id == obj_id)
            if result:
                result.link_template = file_url
                await engine.save(result)
                logger.success(f"[UPLOAD] Обновлено коммерческое предложение {entity_id}: link_template={file_url}")
                return True
            logger.warning(f"[UPLOAD] Коммерческое предложение {entity_id} не найдено")
            return False
        except Exception as e:
            logger.error(f"[UPLOAD] Ошибка при обновлении коммерческого предложения {entity_id}: {str(e)}")
            return False


class StandardFormFileHandler(BaseFileHandler):
    """Обработчик загрузки файлов стандартных форм"""

    def __init__(self):
        super().__init__(SourceType.STANDARD_FORM)

    async def update_entity(self, entity_id: str, file_url: str) -> bool:
        """
        Обновляет путь к файлу стандартной формы

        Args:
            entity_id: ID стандартной формы
            file_url: URL загруженного файла

        Returns:
            bool: True если стандартная форма была обновлена, иначе False
        """
        try:
            obj_id = ObjectId(entity_id)
            result = await engine.find_one(StandardFormContract, StandardFormContract.id == obj_id)
            if result:
                result.file_path = file_url
                await engine.save(result)
                logger.success(f"[UPLOAD] Обновлена стандартная форма {entity_id}: file_path={file_url}")
                return True
            logger.warning(f"[UPLOAD] Стандартная форма {entity_id} не найдена")
            return False
        except Exception as e:
            logger.error(f"[UPLOAD] Ошибка при обновлении стандартной формы {entity_id}: {str(e)}")
            return False


class BannerFileHandler(BaseFileHandler):
    """Обработчик загрузки файлов баннеров"""

    def __init__(self):
        super().__init__(SourceType.BANNER)

    async def update_entity(self, entity_id: str, file_url: str) -> bool:
        """
        Добавляет файл в список вложений баннера

        Args:
            entity_id: ID баннера
            file_url: URL загруженного файла

        Returns:
            bool: True если баннер был обновлен, иначе False
        """
        try:
            banner = await engine.find_one(Banner, Banner.id == entity_id)
            if not banner:
                logger.warning(f"[UPLOAD] Баннер {entity_id} не найден")
                return False

            # Инициализируем attachments если пустой
            if not banner.attachments:
                banner.attachments = []

            # Добавляем файл только если его еще нет в списке
            if file_url not in banner.attachments:
                banner.attachments.append(file_url)
                await engine.save(banner)
                logger.success(f"[UPLOAD] Добавлен файл {file_url} к баннеру {entity_id}")
                return True
            else:
                logger.debug(f"[UPLOAD] Файл {file_url} уже существует в баннере {entity_id}")
                return True

        except Exception as e:
            logger.error(f"[UPLOAD] Ошибка при обновлении баннера {entity_id}: {str(e)}")
            return False


class FileHandlerFactory:
    """Фабрика для создания обработчиков файлов по типу сущности"""

    @staticmethod
    def get_handler(source_type: str) -> Optional[FileHandlerInterface]:
        """
        Возвращает обработчик для указанного типа сущности

        Args:
            source_type: Тип сущности

        Returns:
            Optional[FileHandlerInterface]: Обработчик файлов или None, если тип не поддерживается
        """
        handlers = {
            SourceType.INSTRUCTION: InstructionFileHandler(),
            SourceType.DOCUMENT: DocumentFileHandler(),
            SourceType.COMMERCIAL_OFFER: CommercialOfferFileHandler(),
            SourceType.STANDARD_FORM: StandardFormFileHandler(),
            SourceType.BANNER: BannerFileHandler(),
        }

        return handlers.get(source_type)

import os
import time
from abc import ABC, abstractmethod
from typing import Dict, Optional, Tuple

from fastapi import Request, UploadFile
from loguru import logger

from core.admin_panel.upload_helpers.enums import FileType, SourceType
from core.admin_panel.upload_helpers.exceptions import SaveFileError
from core.admin_panel.upload_helpers.file_handlers import FileHandlerFactory
from core.srv.config import DOCS_DIR, DOCS_URL


class FileUploadHandlerInteface(ABC):
    """Интерфейс для обработки загрузки файлов различных типов"""

    @abstractmethod
    async def process_upload(
        self,
        file: UploadFile,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        variable_name: Optional[str] = None,
    ) -> Dict:
        pass


class BaseFileUploadHandler(FileUploadHandlerInteface):
    """Класс для обработки загрузки файлов различных типов"""

    def __init__(
        self,
        request: Request,
        entity_type: Optional[str] = None,
    ):
        """
        Инициализация обработчика загрузки файлов

        Args:
            request: Объект запроса FastAPI
        """
        self.request = request
        self.base_url = str(request.base_url).rstrip("/")
        self._entity_type = entity_type

        logger.debug(f"[UPLOAD] Инициализирован FileUploadHandler, base_url: {self.base_url}")

    @property
    def entity_type(self) -> str:
        """Тип сущности"""
        return self._entity_type

    async def process_upload(
        self,
        file: UploadFile,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        variable_name: Optional[str] = None,
    ) -> Dict:
        """
        Обрабатывает загрузку файла

        Args:
            file: Загружаемый файл
            entity_type: Тип сущности ('instruction', 'document', 'commercial_offer', 'standard_form', 'banner')
            entity_id: ID сущности
            variable_name: Имя переменной (для обратной совместимости)

        Returns:
            Dict: Результат загрузки файла
        """
        start_time = time.time()
        logger.info(f"[UPLOAD] Начало обработки загрузки файла: {file.filename}")
        logger.debug(
            f"[UPLOAD] Параметры: entity_type={self.entity_type}, entity_id={entity_id}, variable_name={variable_name}"
        )

        try:
            actual_entity_id, actual_entity_type = self._determine_entity_info(
                entity_id, self.entity_type, variable_name
            )
            logger.info(
                f"[UPLOAD] Определены параметры: entity_type={actual_entity_type}, entity_id={actual_entity_id}"
            )

            file_type = self._get_file_type(file)
            logger.info(f"[UPLOAD] Тип файла: {file_type}, сущность: {actual_entity_type}, ID: {actual_entity_id}")

            # Проверяем соответствие типа файла типу сущности через соответствующий обработчик
            handler = FileHandlerFactory.get_handler(actual_entity_type)
            if handler and not handler.validate_file_type(file_type):
                logger.warning(f"[UPLOAD] Неподходящий тип файла {file_type} для сущности {actual_entity_type}")

                file_url, extension = await self._save_file(file)
                logger.success(f"[UPLOAD] Файл успешно сохранен: {file_url}")

            # Обновляем сущность с помощью соответствующего обработчика
            if actual_entity_id and actual_entity_type and actual_entity_id not in ("new", "undefined"):
                success = False
                if handler:
                    success = await handler.update_entity(actual_entity_id, file_url)

                if success:
                    logger.success(f"[UPLOAD] Сущность успешно обновлена: {actual_entity_type}/{actual_entity_id}")
                else:
                    logger.warning(f"[UPLOAD] Не удалось обновить сущность: {actual_entity_type}/{actual_entity_id}")

            elapsed_time = time.time() - start_time
            logger.info(f"[UPLOAD] Обработка файла завершена за {elapsed_time:.2f} сек.")
            return self._format_response(file_url, extension)

        except SaveFileError as e:
            logger.error(f"[UPLOAD] Ошибка при загрузке файла: {str(e)}")
            return self._format_response("", "", "error", f"Ошибка при загрузке: {str(e)}")

        except Exception as e:
            logger.error(f"[UPLOAD] Ошибка при загрузке файла: {str(e)}")
            import traceback

            logger.error(traceback.format_exc())
            return self._format_response("", "", "error", f"Ошибка при загрузке: {str(e)}")

    def _determine_entity_info(
        self, entity_id: Optional[str], entity_type: Optional[str], variable_name: Optional[str]
    ) -> Tuple[str, str]:
        """
        Определяет фактические ID и тип сущности

        Args:
            entity_id: ID сущности
            entity_type: Тип сущности
            variable_name: Имя переменной

        Returns:
            Tuple[str, str]: ID и тип сущности
        """
        actual_entity_id = entity_id or variable_name

        actual_entity_type = entity_type
        if not actual_entity_type and variable_name:
            if variable_name.startswith("document"):
                actual_entity_type = SourceType.DOCUMENT
            else:
                actual_entity_type = SourceType.INSTRUCTION
            logger.debug(f"[UPLOAD] Определен тип сущности по variable_name: {actual_entity_type}")

        return actual_entity_id, actual_entity_type

    async def _save_file(self, file: UploadFile) -> Tuple[str, str]:
        """
        Сохраняет файл на диск с оригинальным именем

        Args:
            file: Загружаемый файл

        Returns:
            Tuple[str, str]: Абсолютный URL файла и тип файла
        """
        filename = file.filename
        extension = filename.split(".")[-1].lower() if "." in filename else ""

        logger.debug(f"[UPLOAD] Сохранение файла: {filename}")

        # Создаем директорию для загрузки, если она не существует
        await self._ensure_upload_dir_exists()

        # Сохраняем файл
        file_path = os.path.join(DOCS_DIR, filename)
        try:
            with open(file_path, "wb") as f:
                content = await file.read()
                f.write(content)
                logger.info(f"[UPLOAD] Файл сохранён: {file_path}, размер: {len(content)} байт")
        except Exception as e:
            logger.error(f"[UPLOAD] Ошибка при сохранении файла {filename}: {str(e)}")
            raise SaveFileError(f"Ошибка при сохранении файла {filename}: {str(e)}")

        # Формируем URL файла
        rel_url = "/".join((DOCS_URL, filename))
        abs_url = f"{self.base_url}{rel_url}"
        logger.info(f"[UPLOAD] URL файла: {abs_url}")

        return abs_url, extension

    async def _ensure_upload_dir_exists(self) -> None:
        """Проверяет и создает директорию для загрузки файлов, если она не существует"""
        if not os.path.exists(DOCS_DIR):
            os.makedirs(DOCS_DIR, exist_ok=True)
            logger.info(f"[UPLOAD] Создана директория для загрузки файлов: {DOCS_DIR}")
        else:
            logger.debug(f"[UPLOAD] Директория для загрузки файлов существует: {DOCS_DIR}")

    def _get_file_type(self, file: UploadFile) -> str:
        """
        Определяет тип файла на основе расширения и MIME-типа

        Args:
            file: Загружаемый файл

        Returns:
            str: Тип файла ('pdf', 'excel', 'image', 'word' или 'other')
        """
        filename = file.filename
        extension = filename.split(".")[-1].lower() if "." in filename else ""
        content_type = file.content_type

        logger.debug(f"[UPLOAD] Определение типа файла: {filename}, content-type: {content_type}")

        extensions = FileType.get_extensions()
        content_types = FileType.get_content_types()

        if extension in extensions[FileType.PDF] or content_type in content_types[FileType.PDF]:
            file_type = FileType.PDF
        elif extension in extensions[FileType.EXCEL] or any(
            content_type.startswith(ct) for ct in content_types[FileType.EXCEL]
        ):
            file_type = FileType.EXCEL
        elif extension in extensions[FileType.IMAGE] or any(
            content_type.startswith(ct) for ct in content_types[FileType.IMAGE]
        ):
            file_type = FileType.IMAGE
        elif extension in extensions[FileType.WORD] or any(
            content_type.startswith(ct) for ct in content_types[FileType.WORD]
        ):
            file_type = FileType.WORD
        else:
            file_type = FileType.OTHER

        logger.debug(f"[UPLOAD] Определен тип файла: {file_type}")
        return file_type

    def _format_response(self, url: str, file_type: str, status: str = "success", message: str = "") -> Dict:
        """
        Форматирует ответ сервера

        Args:
            url: URL загруженного файла
            file_type: Тип файла
            status: Статус операции ('success' или 'error')
            message: Сообщение об ошибке

        Returns:
            Dict: Унифицированный ответ для клиента
        """
        return {
            "status": status,
            "resultCode": 0 if status == "success" else 1,
            "message": message,
            "messages": message,
            "url": url,
            "path": url,
            "type": f".{file_type}" if file_type != FileType.OTHER else "",
        }

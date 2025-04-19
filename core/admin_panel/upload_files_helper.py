import os
from typing import Dict, Optional, Tuple

from fastapi import Request, UploadFile
from loguru import logger
from odmantic import ObjectId

from core.api.apps.documents.models import Documents
from core.api.apps.form_supplier.models import CommercialOfferFile, StandardFormContract
from core.api.apps.instructions.models import Instructions
from core.srv.config import DOCS_DIR, DOCS_URL
from core.srv.db.mongodb import engine


class FileUploadHandler:
    """Класс для обработки загрузки файлов различных типов"""

    def __init__(self, request: Request):
        self.request = request
        self.base_url = str(request.base_url).rstrip("/")

    async def ensure_upload_dir_exists(self) -> None:
        """Проверяет и создает директорию для загрузки файлов, если она не существует"""
        if not os.path.exists(DOCS_DIR):
            os.makedirs(DOCS_DIR, exist_ok=True)
            logger.info(f"[UPLOAD] Создана директория: {DOCS_DIR}")

    async def save_file(self, file: UploadFile) -> Tuple[str, str]:
        """
        Сохраняет файл на диск

        Args:
            file: Загружаемый файл

        Returns:
            Tuple[str, str]: Абсолютный URL файла и тип файла
        """
        filename = file.filename
        extension = filename.split(".")[-1].lower() if "." in filename else ""

        # Создаем директорию для загрузки, если она не существует
        await self.ensure_upload_dir_exists()

        # Сохраняем файл
        file_path = os.path.join(DOCS_DIR, filename)
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
            logger.info(f"[UPLOAD] Файл сохранён: {file_path}, размер: {len(content)} байт")

        # Формируем URL файла
        rel_url = "/".join((DOCS_URL, filename))
        abs_url = f"{self.base_url}{rel_url}"
        logger.info(f"[UPLOAD] URL файла: {abs_url}")

        return abs_url, extension

    def get_file_type(self, file: UploadFile) -> str:
        """
        Определяет тип файла на основе расширения и MIME-типа

        Args:
            file: Загружаемый файл

        Returns:
            str: Тип файла ('pdf', 'excel', 'image' или 'other')
        """
        filename = file.filename
        extension = filename.split(".")[-1].lower() if "." in filename else ""
        content_type = file.content_type

        if extension == "pdf" or content_type == "application/pdf":
            return "pdf"
        elif extension in ("xlsx", "xls") or content_type.startswith("application/vnd."):
            return "excel"
        elif extension in ("jpg", "jpeg", "png") or content_type.startswith("image/"):
            return "image"
        elif extension in ("doc", "docx") or content_type.startswith("application/msword"):
            return "word"
        else:
            return "other"

    def format_response(self, url: str, file_type: str, status: str = "success", message: str = "") -> Dict:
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
            "type": f".{file_type}" if file_type != "other" else "",
        }

    async def update_entity_file_path(self, entity_type: str, entity_id: str, file_url: str) -> bool:
        """
        Обновляет путь к файлу в сущности (Instruction, Document, CommercialOfferFile, StandardFormContract)

        Args:
            entity_type: Тип сущности ('instruction', 'document', 'commercial_offer', 'standard_form')
            entity_id: ID сущности
            file_url: URL загруженного файла

        Returns:
            bool: True если сущность была успешно обновлена, иначе False
        """
        if not entity_id or entity_id in ("new", "undefined"):
            logger.info(f"[UPLOAD] Пропуск обновления сущности: ID '{entity_id}' некорректен")
            return False

        try:
            if entity_type == "instruction":
                # Обновляем инструкцию
                doc = await engine.find_one(Instructions, Instructions.id == entity_id)
                if doc:
                    doc.path = file_url
                    await engine.save(doc)
                    logger.success(f"[UPLOAD] Инструкция обновлена: {entity_id} → {file_url}")
                    return True
                else:
                    logger.warning(f"[UPLOAD] Инструкция с id={entity_id} не найдена")
            elif entity_type == "document":
                # Обновляем документ
                doc = await engine.find_one(Documents, Documents.id == entity_id)
                if doc:
                    doc.file_path = file_url
                    await engine.save(doc)
                    logger.success(f"[UPLOAD] Документ обновлен: {entity_id} → {file_url}")
                    return True
                else:
                    logger.warning(f"[UPLOAD] Документ с id={entity_id} не найден")
            elif entity_type == "commercial_offer":
                try:
                    # Обновляем CommercialOfferFile
                    doc = await engine.find_one(CommercialOfferFile, CommercialOfferFile.id == ObjectId(entity_id))
                    if doc:
                        doc.link_template = file_url
                        await engine.save(doc)
                        logger.success(f"[UPLOAD] CommercialOfferFile обновлен: {entity_id} → {file_url}")
                        return True
                    else:
                        logger.warning(f"[UPLOAD] CommercialOfferFile с id={entity_id} не найден")
                except Exception as e:
                    logger.error(f"[UPLOAD] Ошибка при обновлении CommercialOfferFile: {str(e)}")
                    return False
            elif entity_type == "standard_form":
                try:
                    # Обновляем StandardFormContract
                    doc = await engine.find_one(StandardFormContract, StandardFormContract.id == ObjectId(entity_id))
                    if doc:
                        doc.link = file_url
                        await engine.save(doc)
                        logger.success(f"[UPLOAD] StandardFormContract обновлен: {entity_id} → {file_url}")
                        return True
                    else:
                        logger.warning(f"[UPLOAD] StandardFormContract с id={entity_id} не найден")
                except Exception as e:
                    logger.error(f"[UPLOAD] Ошибка при обновлении StandardFormContract: {str(e)}")
                    return False
            else:
                logger.warning(f"[UPLOAD] Неизвестный тип сущности: {entity_type}")

            return False
        except Exception as e:
            logger.error(f"[UPLOAD] Ошибка при обновлении сущности: {str(e)}")
            return False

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
            entity_type: Тип сущности ('instruction', 'document', 'commercial_offer', 'standard_form')
            entity_id: ID сущности
            variable_name: Имя переменной (для обратной совместимости)

        Returns:
            Dict: Результат загрузки файла
        """
        try:
            # Определяем ID и тип сущности
            actual_entity_id = entity_id or variable_name
            actual_entity_type = entity_type

            # Если тип сущности не указан, пытаемся определить по переменной variable_name
            if not actual_entity_type and variable_name:
                if variable_name.startswith("document"):
                    actual_entity_type = "document"
                else:
                    actual_entity_type = "instruction"

            # Определяем тип файла
            file_type = self.get_file_type(file)
            logger.info(f"[UPLOAD] Тип файла: {file_type}, сущность: {actual_entity_type}, ID: {actual_entity_id}")

            # Проверяем валидность типа файла
            if file_type == "pdf" and actual_entity_type == "instruction":
                pass  # PDF для инструкций - допустимо
            elif file_type == "excel" and actual_entity_type == "instruction":
                pass  # Excel для инструкций (прайс-листов) - допустимо
            elif file_type == "image" and actual_entity_type == "instruction":
                pass  # Изображения для инструкций - допустимо
            elif actual_entity_type == "document":
                pass  # Для документов любой тип файла - допустимо
            elif actual_entity_type in ["commercial_offer", "standard_form"] and file_type == "pdf":
                pass  # PDF файлы для шаблонов - допустимо
            else:
                logger.warning(f"[UPLOAD] Неподдерживаемый тип файла: {file_type} для {actual_entity_type}")

            # Сохраняем файл
            file_url, extension = await self.save_file(file)

            # Обновляем сущность, если указан ID
            if actual_entity_id and actual_entity_type:
                await self.update_entity_file_path(actual_entity_type, actual_entity_id, file_url)

            # Возвращаем унифицированный ответ
            return self.format_response(file_url, extension)

        except Exception as e:
            logger.error(f"[UPLOAD] Ошибка при загрузке файла: {str(e)}")
            import traceback

            logger.error(traceback.format_exc())
            return self.format_response("", "", "error", f"Ошибка при загрузке: {str(e)}")

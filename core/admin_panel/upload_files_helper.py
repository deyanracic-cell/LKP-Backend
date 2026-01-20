import os
import time
from typing import Dict, Optional, Tuple
from urllib.parse import unquote, urlparse

from fastapi import Request, UploadFile
from loguru import logger
from odmantic import ObjectId

from core.api.apps.documents.models import Documents
from core.api.apps.form_supplier.models import CommercialOfferFile, StandardFormContract
from core.api.apps.instructions.models import Instructions
from core.base.models import Legitimacy, Politics
from core.srv.config import DOCS_DIR, DOCS_URL
from core.srv.db.mongodb import engine


class FileUploadHandler:
    """Класс для обработки загрузки файлов различных типов"""

    # Константы для типов файлов
    FILE_TYPE_PDF = "pdf"
    FILE_TYPE_EXCEL = "excel"
    FILE_TYPE_IMAGE = "image"
    FILE_TYPE_WORD = "word"
    FILE_TYPE_OTHER = "other"

    # Константы для типов сущностей
    ENTITY_TYPE_INSTRUCTION = "instruction"
    ENTITY_TYPE_DOCUMENT = "document"
    ENTITY_TYPE_COMMERCIAL_OFFER = "commercial_offer"
    ENTITY_TYPE_STANDARD_FORM = "standard_form"
    ENTITY_TYPE_LEGITIMACY = "legitimacy"
    ENTITY_TYPE_POLITICS = "politics"

    # Карта допустимых типов файлов для сущностей
    ENTITY_ALLOWED_TYPES = {
        ENTITY_TYPE_INSTRUCTION: [FILE_TYPE_PDF, FILE_TYPE_EXCEL, FILE_TYPE_IMAGE],
        ENTITY_TYPE_DOCUMENT: [FILE_TYPE_PDF, FILE_TYPE_WORD, FILE_TYPE_EXCEL, FILE_TYPE_IMAGE, FILE_TYPE_OTHER],
        ENTITY_TYPE_COMMERCIAL_OFFER: [FILE_TYPE_PDF],
        ENTITY_TYPE_STANDARD_FORM: [FILE_TYPE_PDF, FILE_TYPE_WORD],
        ENTITY_TYPE_LEGITIMACY: [FILE_TYPE_PDF, FILE_TYPE_WORD, FILE_TYPE_EXCEL, FILE_TYPE_IMAGE, FILE_TYPE_OTHER],
        ENTITY_TYPE_POLITICS: [FILE_TYPE_PDF, FILE_TYPE_WORD, FILE_TYPE_EXCEL, FILE_TYPE_IMAGE, FILE_TYPE_OTHER],
    }

    def __init__(self, request: Request):
        """
        Инициализация обработчика загрузки файлов

        Args:
            request: Объект запроса FastAPI
        """
        self.request = request
        self.base_url = str(request.base_url).rstrip("/")
        logger.debug(f"[UPLOAD] Инициализирован FileUploadHandler, base_url: {self.base_url}")

    async def process_upload(
        self,
        file: UploadFile,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        variable_name: Optional[str] = None,
    ) -> Dict:
        """
        Обрабатывает загрузку файла.

        Args:
            file: Загружаемый файл
            entity_type: Тип сущности ('instruction', 'document', 'commercial_offer', 'standard_form')
            entity_id: ID сущности
            variable_name: Имя переменной (для обратной совместимости)

        Returns:
            Dict: Результат загрузки файла
        """
        start_time = time.time()
        logger.info(f"[UPLOAD] Начало обработки загрузки файла: {file.filename}")
        logger.debug(
            f"[UPLOAD] Параметры: entity_type={entity_type}, entity_id={entity_id}, variable_name={variable_name}"
        )

        try:
            # Валидация для politics: запрет .exe и ограничение 10МБ
            if entity_type == self.ENTITY_TYPE_POLITICS:
                if file.filename.lower().endswith(".exe"):
                    logger.warning(f"[UPLOAD] Попытка загрузить запрещенный .exe файл для politics: {file.filename}")
                    return self._format_response("", "", "error", "Файлы .exe запрещены для загрузки")

                max_size = 10 * 1024 * 1024  # 10МБ
                if hasattr(file, "size") and file.size > max_size:
                    logger.warning(f"[UPLOAD] Файл превышает 10МБ для politics: {file.size} bytes")
                    return self._format_response("", "", "error", "Размер файла превышает 10МБ")

            actual_entity_id, actual_entity_type = self._determine_entity_info(entity_id, entity_type, variable_name)
            logger.info(
                f"[UPLOAD] Определены параметры: entity_type={actual_entity_type}, entity_id={actual_entity_id}"
            )

            file_type = self._get_file_type(file)
            logger.info(f"[UPLOAD] Тип файла: {file_type}, сущность: {actual_entity_type}, ID: {actual_entity_id}")

            if not self._validate_file_type(file_type, actual_entity_type):
                logger.warning(f"[UPLOAD] Неподходящий тип файла {file_type} для сущности {actual_entity_type}")

            try:
                file_url, extension = await self._save_file(file)
                logger.success(f"[UPLOAD] Файл успешно сохранен: {file_url}")
            except Exception as e:
                logger.error(f"[UPLOAD] Ошибка при сохранении файла: {str(e)}")
                return self._format_response("", "", "error", f"Ошибка при сохранении файла: {str(e)}")

            if actual_entity_id and actual_entity_type and actual_entity_id not in ("new", "undefined"):
                # Передаем метаданные файла для типов, которые это поддерживают
                success = await self._update_entity_file_path(
                    actual_entity_type,
                    actual_entity_id,
                    file_url,
                    file_name=file.filename,
                    file_size=file.size if hasattr(file, "size") else 0,
                    content_type=file.content_type or "",
                )
                if success:
                    logger.success(f"[UPLOAD] Сущность успешно обновлена: {actual_entity_type}/{actual_entity_id}")
                else:
                    logger.warning(f"[UPLOAD] Не удалось обновить сущность: {actual_entity_type}/{actual_entity_id}")

            elapsed_time = time.time() - start_time
            logger.info(f"[UPLOAD] Обработка файла завершена за {elapsed_time:.2f} сек.")
            return self._format_response(file_url, extension)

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
                actual_entity_type = self.ENTITY_TYPE_DOCUMENT
            else:
                actual_entity_type = self.ENTITY_TYPE_INSTRUCTION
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
            raise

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

        if extension == "pdf" or content_type == "application/pdf":
            file_type = self.FILE_TYPE_PDF
        elif extension in ("xlsx", "xls") or content_type.startswith("application/vnd."):
            file_type = self.FILE_TYPE_EXCEL
        elif extension in ("jpg", "jpeg", "png") or content_type.startswith("image/"):
            file_type = self.FILE_TYPE_IMAGE
        elif extension in ("doc", "docx") or content_type.startswith("application/msword"):
            file_type = self.FILE_TYPE_WORD
        else:
            file_type = self.FILE_TYPE_OTHER

        logger.debug(f"[UPLOAD] Определен тип файла: {file_type}")
        return file_type

    @staticmethod
    def delete_file_from_disk(file_url: str) -> bool:
        """
        Удаляет файл с диска по URL

        Args:
            file_url: Полный URL файла (например: http://localhost/docs/file.pdf) или относительный путь

        Returns:
            bool: True если файл успешно удален или не существует, False при ошибке
        """
        if not file_url:
            logger.warning("[DELETE_FILE] Пустой URL файла, нечего удалять")
            return True

        try:
            # Парсим URL и извлекаем путь
            parsed_url = urlparse(file_url)
            url_path = unquote(parsed_url.path)  # Декодируем %20 и т.д.

            # Убираем префикс /docs/ если есть
            if url_path.startswith(DOCS_URL + "/"):
                filename = url_path[len(DOCS_URL) + 1 :]
            elif url_path.startswith(DOCS_URL):
                filename = url_path[len(DOCS_URL) :]
            else:
                # Если путь не начинается с /docs/, пробуем взять имя файла
                filename = os.path.basename(url_path)

            # Формируем полный путь к файлу
            file_path = os.path.join(DOCS_DIR, filename)
            file_path = os.path.normpath(file_path)  # Нормализуем путь

            # Проверка безопасности: файл должен быть внутри DOCS_DIR
            if not file_path.startswith(os.path.normpath(DOCS_DIR)):
                logger.error(f"[DELETE_FILE] Попытка удалить файл за пределами DOCS_DIR: {file_path}")
                return False

            # Проверяем существует ли файл
            if not os.path.exists(file_path):
                logger.info(f"[DELETE_FILE] Файл не существует (уже удален?): {file_path}")
                return True

            # Проверяем что это файл, а не директория
            if not os.path.isfile(file_path):
                logger.error(f"[DELETE_FILE] Путь не является файлом: {file_path}")
                return False

            # Удаляем файл
            os.remove(file_path)
            logger.success(f"[DELETE_FILE] Файл успешно удален: {file_path}")
            return True

        except PermissionError as e:
            logger.error(f"[DELETE_FILE] Нет прав для удаления файла {file_url}: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"[DELETE_FILE] Ошибка при удалении файла {file_url}: {str(e)}")
            import traceback

            logger.error(traceback.format_exc())
            return False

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
        response = {
            "status": status,
            "resultCode": 0 if status == "success" else 1,
            "message": message,
            "messages": message,
            "url": url,
            "path": url,
            "type": f".{file_type}" if file_type != self.FILE_TYPE_OTHER else "",
        }
        logger.debug(f"[UPLOAD] Формирование ответа: status={status}, url={url}")
        return response

    async def _update_entity_file_path(
        self,
        entity_type: str,
        entity_id: str,
        file_url: str,
        file_name: str = "",
        file_size: int = 0,
        content_type: str = "",
    ) -> bool:
        """
        Обновляет путь к файлу в сущности (Instruction, Document, CommercialOfferFile, StandardFormContract,
        Legitimacy, Politics).

        Args:
            entity_type: Тип сущности ('instruction', 'document', 'commercial_offer', 'standard_form',
                          'legitimacy', 'politics')
            entity_id: ID сущности
            file_url: URL загруженного файла
            file_name: Имя файла (опционально, для типов поддерживающих метаданные)
            file_size: Размер файла (опционально, для типов поддерживающих метаданные)
            content_type: MIME-тип (опционально, для типов поддерживающих метаданные)

        Returns:
            bool: True если сущность была успешно обновлена, иначе False
        """
        if not entity_id or entity_id in ("new", "undefined"):
            logger.info(f"[UPLOAD] Пропуск обновления сущности: ID '{entity_id}' некорректен")
            return False

        logger.info(f"[UPLOAD] Обновление сущности: тип={entity_type}, id={entity_id}, url={file_url}")

        try:
            # Для типов с поддержкой attachments передаем дополнительные параметры
            if entity_type == self.ENTITY_TYPE_LEGITIMACY:
                return await self._update_legitimacy(entity_id, file_url, file_name, file_size, content_type)

            if entity_type == self.ENTITY_TYPE_POLITICS:
                return await self._update_politics(entity_id, file_url, file_name, file_size, content_type)

            if entity_type == self.ENTITY_TYPE_DOCUMENT:
                return await self._update_documents(entity_id, file_url, file_name, file_size, content_type)

            # Для остальных типов используем простую сигнатуру
            update_methods = {
                self.ENTITY_TYPE_INSTRUCTION: self._update_instruction,
                self.ENTITY_TYPE_COMMERCIAL_OFFER: self._update_commercial_offer,
                self.ENTITY_TYPE_STANDARD_FORM: self._update_standard_form,
            }

            if entity_type in update_methods:
                return await update_methods[entity_type](entity_id, file_url)

            logger.warning(f"[UPLOAD] Неизвестный тип сущности: {entity_type}")
            return False

        except Exception as e:
            logger.error(f"[UPLOAD] Ошибка при обновлении сущности: {str(e)}")
            return False

    async def _update_instruction(self, entity_id: str, file_url: str) -> bool:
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

    async def _update_commercial_offer(self, entity_id: str, file_url: str) -> bool:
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

    async def _update_standard_form(self, entity_id: str, file_url: str) -> bool:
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

    async def _update_legitimacy(
        self, entity_id: str, file_url: str, file_name: str = "", file_size: int = 0, content_type: str = ""
    ) -> bool:
        """
        Добавляет новое вложение к легитимности

        Args:
            entity_id: ID легитимности
            file_url: URL загруженного файла
            file_name: Имя файла
            file_size: Размер файла в байтах
            content_type: MIME-тип файла

        Returns:
            bool: True если вложение было добавлено, иначе False
        """
        try:
            from datetime import datetime

            obj_id = ObjectId(entity_id)
            result = await engine.find_one(Legitimacy, Legitimacy.id == obj_id)
            if result:
                # Инициализируем attachments если None
                if result.attachments is None:
                    result.attachments = []

                # Создаем новое вложение
                new_attachment = {
                    "file_url": file_url,
                    "file_name": file_name,
                    "uploaded_at": datetime.now().isoformat(),
                    "file_size": file_size,
                    "content_type": content_type,
                }

                # Добавляем в массив
                result.attachments.append(new_attachment)

                await engine.save(result)
                logger.success(f"[UPLOAD] Добавлено вложение к легитимности {entity_id}: {file_name}")
                return True
            logger.warning(f"[UPLOAD] Легитимность {entity_id} не найдена")
            return False
        except Exception as e:
            logger.error(f"[UPLOAD] Ошибка при добавлении вложения к легитимности {entity_id}: {str(e)}")
            return False

    async def _update_politics(
        self, entity_id: str, file_url: str, file_name: str = "", file_size: int = 0, content_type: str = ""
    ) -> bool:
        """
        Добавляет новое вложение к политике.

        Args:
            entity_id: ID политики
            file_url: URL загруженного файла
            file_name: Имя файла
            file_size: Размер файла в байтах
            content_type: MIME-тип файла

        Returns:
            bool: True если вложение было добавлено, иначе False
        """
        try:
            from datetime import datetime

            obj_id = ObjectId(entity_id)
            result = await engine.find_one(Politics, Politics.id == obj_id)
            if result:
                # Инициализируем attachments если None
                if result.attachments is None:
                    result.attachments = []

                # Создаем новое вложение
                new_attachment = {
                    "file_url": file_url,
                    "file_name": file_name,
                    "uploaded_at": datetime.now().isoformat(),
                    "file_size": file_size,
                    "content_type": content_type,
                }

                # Добавляем в массив
                result.attachments.append(new_attachment)

                await engine.save(result)
                logger.success(f"[UPLOAD] Добавлено вложение к политике {entity_id}: {file_name}")
                return True
            logger.warning(f"[UPLOAD] Политика {entity_id} не найдена")
            return False
        except Exception as e:
            logger.error(f"[UPLOAD] Ошибка при добавлении вложения к политике {entity_id}: {str(e)}")
            return False

    async def _update_documents(
        self, entity_id: str, file_url: str, file_name: str = "", file_size: int = 0, content_type: str = ""
    ) -> bool:
        """
        Добавляет новое вложение к документу.

        Args:
            entity_id: ID документа
            file_url: URL загруженного файла
            file_name: Имя файла
            file_size: Размер файла в байтах
            content_type: MIME-тип файла

        Returns:
            bool: True если вложение было добавлено, иначе False
        """
        try:
            from datetime import datetime

            result = await engine.find_one(Documents, Documents.id == entity_id)
            if result:
                # Инициализируем attachments если None
                if result.attachments is None:
                    result.attachments = []

                # Создаем новое вложение
                new_attachment = {
                    "file_url": file_url,
                    "file_name": file_name,
                    "uploaded_at": datetime.now().isoformat(),
                    "file_size": file_size,
                    "content_type": content_type,
                }

                # Добавляем в массив
                result.attachments.append(new_attachment)

                await engine.save(result)
                logger.success(f"[UPLOAD] Добавлено вложение к документу {entity_id}: {file_name}")
                return True
            logger.warning(f"[UPLOAD] Документ {entity_id} не найден")
            return False
        except Exception as e:
            logger.error(f"[UPLOAD] Ошибка при добавлении вложения к документу {entity_id}: {str(e)}")
            return False

    def _validate_file_type(self, file_type: str, entity_type: str) -> bool:
        """
        Проверяет соответствие типа файла типу сущности

        Args:
            file_type: Тип файла
            entity_type: Тип сущности

        Returns:
            bool: True если тип файла соответствует типу сущности
        """
        # Если тип сущности не указан или не в списке, то разрешаем любой тип файла
        if not entity_type or entity_type not in self.ENTITY_ALLOWED_TYPES:
            logger.debug(f"[UPLOAD] Тип сущности '{entity_type}' не задан или не в списке, разрешены любые файлы")
            return True

        # Проверяем допустимость типа файла для данной сущности
        allowed_types = self.ENTITY_ALLOWED_TYPES[entity_type]
        is_valid = file_type in allowed_types

        if is_valid:
            logger.debug(f"[UPLOAD] Тип файла '{file_type}' допустим для сущности '{entity_type}'")
        else:
            logger.warning(
                f"[UPLOAD] Тип файла '{file_type}' не допустим для сущности '{entity_type}'. "
                f"Разрешены: {', '.join(allowed_types)}"
            )

        return is_valid

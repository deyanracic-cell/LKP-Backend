import os

from fastapi import APIRouter, File, Form, Request, UploadFile
from fastapi.templating import Jinja2Templates
from loguru import logger

from core.api.apps.documents.models import Documents
from core.api.apps.instructions.models import Instructions
from core.srv.config import DOCS_DIR, DOCS_URL, STATIC_DIR
from core.srv.db.mongodb import engine

templates = Jinja2Templates(directory=STATIC_DIR)
router = APIRouter()


# iframe загрузка изображения
@router.get("/iframe_upload_img/{variable_name}")
async def upload_img(request: Request, variable_name, id: str = None):
    return templates.TemplateResponse(
        "/admin/templates/main/upload_img.html",
        {"request": request, "variable_name": id or variable_name},
    )


# iframe загрузка документа
@router.get("/iframe_upload_pdf/{variable_name}")
async def upload_pdf(request: Request, variable_name, id: str = None):
    return templates.TemplateResponse(
        "/admin/templates/main/upload_pdf.html",
        {"request": request, "variable_name": id or variable_name},
    )


# iframe загрузка Excel-файла
@router.get("/iframe_upload_excel/{variable_name}")
async def upload_excel(request: Request, variable_name, id: str = None):
    return templates.TemplateResponse(
        "/admin/templates/main/upload_excel.html",
        {"request": request, "file_id": id or variable_name},
    )


# iframe загрузка файла любого типа
@router.get("/iframe_upload_file/{variable_name}")
async def upload_file_iframe(request: Request, variable_name, id: str = None):
    return templates.TemplateResponse(
        "/admin/templates/main/upload_file.html",
        {"request": request, "variable_name": id or variable_name},
    )


@router.post("/upload_img/")
async def create_upload_files(request: Request, file: UploadFile = File(...), instruction_id: str = Form(None)):
    try:
        logger.info(f"[UPLOAD_IMG] Получен файл: {file.filename}, ID инструкции: {instruction_id}")

        content_type = file.content_type
        file_type = content_type.split("/")[-1] if "/" in content_type else ""

        filename = file.filename
        extension = filename.split(".")[-1].lower()

        if file_type == "jpeg" or extension in ("jpg", "jpeg"):
            type_ = ".jpg"
        elif file_type == "png" or extension == "png":
            type_ = ".png"
        else:
            return {"resultCode": 1, "messages": "Неверный тип файла! Принимаются только JPG, JPEG и PNG."}

        rel_url = "/".join((DOCS_URL, filename))
        # Использовать URL из запроса
        base_url = str(request.base_url).rstrip("/")
        abs_url = f"{base_url}{rel_url}"

        await _create_path_not_exists(prefix="UPLOAD_IMG")

        file_path = os.path.join(DOCS_DIR, filename)
        with open(file_path, "wb") as image:
            content = await file.read()
            image.write(content)
            logger.info(f"[UPLOAD_IMG] Файл сохранён в: {file_path}, размер: {len(content)} байт")

        # Если передан ID инструкции, обновляем запись в MongoDB
        if instruction_id:
            doc = await engine.find_one(Instructions, Instructions.id == instruction_id)
            if doc:
                doc.path = abs_url
                await engine.save(doc)
                logger.success(f"[UPLOAD_IMG] MongoDB обновлена: {instruction_id} → {abs_url}")
            else:
                logger.warning(f"[UPLOAD_IMG] Инструкция с id={instruction_id} не найдена")

        return {"resultCode": 0, "messages": [], "url": abs_url, "type": type_}
    except Exception as e:
        logger.error(f"[UPLOAD_IMG] Ошибка при загрузке: {str(e)}")
        return {"resultCode": 1, "messages": f"Ошибка при загрузке: {str(e)}"}


@router.post("/upload_excel")
async def upload_excel_file(request: Request, file: UploadFile = File(...), instruction_id: str = Form(None)):
    try:
        logger.info(f"[UPLOAD_EXCEL] Получен файл: {file.filename}, ID инструкции: {instruction_id}")

        filename = file.filename
        extension = filename.split(".")[-1].lower()

        # Проверка расширения файла
        if extension not in ("xlsx", "xls"):
            return {
                "status": "error",
                "message": "Неверный тип файла! Принимаются только файлы Excel (.xlsx, .xls)",
            }

        await _create_path_not_exists(prefix="UPLOAD_EXCEL")

        # Сохранение файла
        rel_url = "/".join((DOCS_URL, filename))
        base_url = str(request.base_url).rstrip("/")
        abs_url = f"{base_url}{rel_url}"

        file_path = os.path.join(DOCS_DIR, filename)
        with open(file_path, "wb") as excel_file:
            content = await file.read()
            excel_file.write(content)
            logger.info(f"[UPLOAD_EXCEL] Файл сохранён в: {file_path}, размер: {len(content)} байт")

        # Если передан ID инструкции, обновляем запись в MongoDB
        if instruction_id:
            doc = await engine.find_one(Instructions, Instructions.id == instruction_id)
            if doc:
                doc.path = abs_url
                await engine.save(doc)
                logger.success(f"[UPLOAD_EXCEL] MongoDB обновлена: {instruction_id} → {abs_url}")
            else:
                logger.warning(f"[UPLOAD_EXCEL] Инструкция с id={instruction_id} не найдена")

        return {"status": "success", "path": abs_url, "type": f".{extension}"}
    except Exception as e:
        logger.error(f"[UPLOAD_EXCEL] Ошибка при загрузке файла: {str(e)}")
        return {"status": "error", "message": f"Ошибка при загрузке файла: {str(e)}"}


@router.post("/upload_pdf")
async def upload_pdf_file(request: Request, file: UploadFile = File(...), instruction_id: str = Form(None)):
    try:
        logger.info(f"[UPLOAD_PDF] Получен файл: {file.filename}, ID инструкции: {instruction_id}")

        filename = file.filename
        extension = filename.split(".")[-1].lower()

        # Проверка расширения файла
        if extension != "pdf":
            return {"resultCode": 1, "messages": "Неверный тип файла! Принимаются только PDF файлы."}

        await _create_path_not_exists(prefix="UPLOAD_PDF")

        # Сохранение файла
        rel_url = "/".join((DOCS_URL, filename))
        base_url = str(request.base_url).rstrip("/")
        abs_url = f"{base_url}{rel_url}"

        file_path = os.path.join(DOCS_DIR, filename)
        with open(file_path, "wb") as pdf_file:
            content = await file.read()
            pdf_file.write(content)
            logger.info(f"[UPLOAD_PDF] Файл сохранён в: {file_path}, размер: {len(content)} байт")

        # Если передан ID инструкции, обновляем запись в MongoDB
        if instruction_id:
            doc = await engine.find_one(Instructions, Instructions.id == instruction_id)
            if doc:
                doc.path = abs_url
                await engine.save(doc)
                logger.success(f"[UPLOAD_PDF] MongoDB обновлена: {instruction_id} → {abs_url}")
            else:
                logger.warning(f"[UPLOAD_PDF] Инструкция с id={instruction_id} не найдена")

        return {"resultCode": 0, "messages": [], "url": abs_url, "type": ".pdf"}
    except Exception as e:
        logger.error(f"[UPLOAD_PDF] Ошибка при загрузке PDF файла: {str(e)}")
        return {"resultCode": 1, "messages": f"Ошибка при загрузке файла: {str(e)}"}


@router.post("/upload")
async def upload_file(request: Request, file: UploadFile = File(...), instruction_id: str = Form(None)):
    """
    Универсальный обработчик загрузки файлов
    Поддерживает различные типы файлов (изображения, PDF, Excel)
    """
    try:
        logger.info(f"[UPLOAD_FILE] Получен файл: {file.filename}, ID инструкции: {instruction_id}")

        if not instruction_id:
            logger.warning("[UPLOAD_FILE] Не указан ID инструкции")
            return {"resultCode": 1, "messages": "Не указан ID инструкции"}

        filename = file.filename
        extension = filename.split(".")[-1].lower()
        content_type = file.content_type

        # Определение типа файла на основе расширения или MIME-типа
        file_type = None
        if extension in ("jpg", "jpeg", "png") or content_type.startswith("image/"):
            file_type = "image"
        elif extension == "pdf" or content_type == "application/pdf":
            file_type = "pdf"
        elif extension in ("xlsx", "xls") or content_type.startswith("application/vnd."):
            file_type = "excel"
        else:
            logger.warning(f"[UPLOAD_FILE] Неподдерживаемый тип файла: {extension}, content-type: {content_type}")
            return {"resultCode": 1, "messages": f"Неподдерживаемый тип файла: {extension}"}

        logger.info(f"[UPLOAD_FILE] Определен тип файла: {file_type}")

        await _create_path_not_exists(prefix="UPLOAD_FILE")

        abs_url = await _save_file(file, filename, request, prefix="UPLOAD_FILE")

        # Обновляем запись в MongoDB
        doc = await engine.find_one(Instructions, Instructions.id == instruction_id)
        if not doc:
            logger.warning(f"[UPLOAD_FILE] Документ с id={instruction_id} не найден.")
            return {"resultCode": 1, "messages": f"Инструкция с ID {instruction_id} не найдена."}

        logger.info(f"[UPLOAD_FILE] Найдена инструкция: {doc.title}, текущий путь: {doc.path}")

        # Обновляем путь к файлу
        doc.path = abs_url
        await engine.save(doc)
        logger.success(f"[UPLOAD_FILE] MongoDB обновлена: {instruction_id} → {abs_url}")

        # Формируем ответ в зависимости от типа файла
        if file_type == "image":
            return {"resultCode": 0, "messages": [], "url": abs_url, "type": f".{extension}"}
        elif file_type == "excel":
            return {"status": "success", "path": abs_url, "type": f".{extension}"}
        elif file_type == "pdf":
            return {"resultCode": 0, "messages": [], "url": abs_url, "type": ".pdf"}
        else:
            return {"resultCode": 0, "messages": [], "url": abs_url, "type": f".{extension}"}

    except Exception as e:
        logger.error(f"[UPLOAD_FILE] Ошибка при загрузке: {str(e)}")
        import traceback

        logger.error(traceback.format_exc())
        return {"resultCode": 1, "messages": f"Ошибка: {str(e)}"}


@router.post("/upload_document")
async def upload_document_file(request: Request, file: UploadFile = File(...), document_id: str = Form(None)):
    """
    Обработчик загрузки файлов для документов
    Поддерживает различные типы файлов и обновляет модель Documents
    """
    try:
        logger.info(f"[UPLOAD_DOCUMENT] Получен файл: {file.filename}, ID документа: {document_id}")

        # Если ID не указан или указан как 'document', это загрузка для нового документа
        if not document_id or document_id == "document" or document_id == "new":
            logger.info("[UPLOAD_DOCUMENT] Загрузка для нового документа, создаем временный файл")
            filename = file.filename
            extension = filename.split(".")[-1].lower()

            await _create_path_not_exists(prefix="UPLOAD_DOCUMENT")

            abs_url = await _save_file(file, filename, request)

            return {
                "resultCode": 0,
                "status": "success",
                "messages": [],
                "url": abs_url,
                "path": abs_url,
                "type": f".{extension}",
            }

        filename = file.filename
        extension = filename.split(".")[-1].lower()

        await _create_path_not_exists(prefix="UPLOAD_DOCUMENT")

        abs_url = await _save_file(file, filename, request, prefix="UPLOAD_DOCUMENT")

        # Обновляем запись в MongoDB (модель Documents)
        doc = await engine.find_one(Documents, Documents.id == document_id)
        if not doc:
            logger.warning(f"[UPLOAD_DOCUMENT] Документ с id={document_id} не найден.")
            return {"resultCode": 1, "messages": f"Документ с ID {document_id} не найден."}

        logger.info(f"[UPLOAD_DOCUMENT] Найден документ: {doc.title}, текущий путь: {doc.file_path}")

        # Обновляем путь к файлу
        doc.file_path = abs_url
        await engine.save(doc)
        logger.success(f"[UPLOAD_DOCUMENT] MongoDB обновлена: {document_id} → {abs_url}")

        # Возвращаем унифицированный ответ, который содержит и url и path для совместимости
        return {
            "resultCode": 0,
            "status": "success",
            "messages": [],
            "url": abs_url,
            "path": abs_url,
            "type": f".{extension}",
        }

    except Exception as e:
        logger.error(f"[UPLOAD_DOCUMENT] Ошибка при загрузке: {str(e)}")
        import traceback

        logger.error(traceback.format_exc())
        return {"resultCode": 1, "messages": f"Ошибка: {str(e)}"}


async def _save_file(file, filename, request, prefix: str = "UPLOAD"):
    save_path = os.path.join(DOCS_DIR, filename)

    with open(save_path, "wb") as f:
        content = await file.read()
        f.write(content)
        logger.info(f"[{prefix}] Файл сохранён в: {save_path}, размер: {len(content)} байт")

    rel_url = "/".join((DOCS_URL, filename))
    base_url = str(request.base_url).rstrip("/")
    abs_url = f"{base_url}{rel_url}"

    logger.info(f"[{prefix}] Полный URL файла: {abs_url}")
    return abs_url


async def _create_path_not_exists(prefix: str = "UPLOAD"):
    # Проверяем существование директории
    if not os.path.exists(DOCS_DIR):
        os.makedirs(DOCS_DIR, exist_ok=True)
        logger.info(f"[{prefix}] Создана директория: {DOCS_DIR}")

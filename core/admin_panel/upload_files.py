from fastapi import APIRouter, File, Form, Request, UploadFile
from fastapi.templating import Jinja2Templates
from loguru import logger

from core.admin_panel.upload_files_helper import FileUploadHandler
from core.srv.config import STATIC_DIR

templates = Jinja2Templates(directory=STATIC_DIR)
router = APIRouter()


# Единый эндпоинт для загрузки файлов
@router.post("/upload")
async def universal_upload(
    request: Request,
    file: UploadFile = File(...),
    entity_type: str = Form(None),
    entity_id: str = Form(None),
    variable_name: str = Form(None),
    instruction_id: str = Form(None),
    document_id: str = Form(None),
):
    """
    Универсальный эндпоинт для загрузки файлов любого типа

    Args:
        request: Запрос
        file: Загружаемый файл
        entity_type: Тип сущности ('instruction' или 'document')
        entity_id: ID сущности
        variable_name: Имя переменной (для обратной совместимости)
        instruction_id: ID инструкции (для обратной совместимости)
        document_id: ID документа (для обратной совместимости)

    Returns:
        Dict: Результат загрузки файла
    """
    logger.info(f"[UPLOAD_API] Получен запрос на загрузку файла: {file.filename}")

    # Определяем фактический ID сущности
    actual_entity_id = entity_id or instruction_id or document_id or variable_name

    # Определяем фактический тип сущности
    actual_entity_type = entity_type
    if not actual_entity_type:
        if document_id:
            actual_entity_type = "document"
        elif instruction_id:
            actual_entity_type = "instruction"

    logger.info(f"[UPLOAD_API] Определены параметры: entity_type={actual_entity_type}, entity_id={actual_entity_id}")

    # Создаем обработчик и обрабатываем загрузку
    handler = FileUploadHandler(request)
    result = await handler.process_upload(file, actual_entity_type, actual_entity_id, variable_name)

    # Логируем результат операции
    if result.get("status") == "success":
        logger.success(f"[UPLOAD_API] Файл успешно загружен: {result.get('url')}")
    else:
        logger.error(f"[UPLOAD_API] Ошибка при загрузке файла: {result.get('message')}")

    return result


# Для обратной совместимости
@router.post("/upload_img")
async def upload_img(request: Request, file: UploadFile = File(...), instruction_id: str = Form(None)):
    logger.info(f"[UPLOAD_API] Запрос на загрузку изображения: {file.filename}, instruction_id={instruction_id}")
    handler = FileUploadHandler(request)
    return await handler.process_upload(file, "instruction", instruction_id)


@router.post("/upload_excel")
async def upload_excel(request: Request, file: UploadFile = File(...), instruction_id: str = Form(None)):
    logger.info(f"[UPLOAD_API] Запрос на загрузку Excel: {file.filename}, instruction_id={instruction_id}")
    handler = FileUploadHandler(request)
    return await handler.process_upload(file, "instruction", instruction_id)


@router.post("/upload_pdf")
async def upload_pdf(request: Request, file: UploadFile = File(...), instruction_id: str = Form(None)):
    logger.info(f"[UPLOAD_API] Запрос на загрузку PDF: {file.filename}, instruction_id={instruction_id}")
    handler = FileUploadHandler(request)
    return await handler.process_upload(file, "instruction", instruction_id)


@router.post("/upload_document")
async def upload_document(request: Request, file: UploadFile = File(...), document_id: str = Form(None)):
    logger.info(f"[UPLOAD_API] Запрос на загрузку документа: {file.filename}, document_id={document_id}")
    handler = FileUploadHandler(request)
    return await handler.process_upload(file, "document", document_id)


# iframe для загрузки файлов
@router.get("/iframe_upload/{entity_type}/{variable_name}")
async def iframe_upload(request: Request, entity_type: str, variable_name: str, id: str = None):
    """
    Универсальный эндпоинт для отображения iframe загрузки файлов

    Args:
        request: Запрос
        entity_type: Тип сущности ('instruction' или 'document')
        variable_name: Имя переменной
        id: ID сущности

    Returns:
        TemplateResponse: iframe для загрузки файлов
    """
    logger.info(
        f"[UPLOAD_API] Запрос iframe для загрузки: entity_type={entity_type}, variable_name={variable_name}, id={id}"
    )

    accept_types = "*/*"
    file_label = "файл"
    file_type = "file"

    # Настраиваем параметры в зависимости от типа сущности
    if entity_type == "pdf":
        accept_types = "application/pdf"
        file_label = "PDF"
        file_type = "pdf"
    elif entity_type == "excel":
        accept_types = ".xlsx,.xls"
        file_label = "Excel файл"
        file_type = "excel"
    elif entity_type == "img" or entity_type == "image":
        accept_types = "image/jpeg,image/png,image/jpg"
        file_label = "изображение"
        file_type = "image"

    # Определяем ID сущности
    entity_id = id or variable_name

    # Определяем родительское поле для обновления
    parent_field_id = f"{entity_type}_file"
    if entity_type == "instruction":
        parent_field_id = "instruction"
    elif entity_type == "document":
        parent_field_id = "document_file"

    return templates.TemplateResponse(
        "/admin/templates/main/upload_file.html",
        {
            "request": request,
            "entity_type": entity_type,
            "entity_id": entity_id,
            "variable_name": variable_name,
            "file_label": file_label,
            "file_type": file_type,
            "accept_types": accept_types,
            "parent_field_id": parent_field_id,
            "upload_url": "/admin/upload_files/upload",
        },
    )


# Маршруты для обратной совместимости
@router.get("/iframe_upload_img/{variable_name}")
async def upload_img_iframe(request: Request, variable_name: str, id: str = None):
    logger.info(f"[UPLOAD_API] Запрос iframe для загрузки изображения: variable_name={variable_name}, id={id}")
    return await iframe_upload(request, "image", variable_name, id)


@router.get("/iframe_upload_pdf/{variable_name}")
async def upload_pdf_iframe(request: Request, variable_name: str, id: str = None):
    logger.info(f"[UPLOAD_API] Запрос iframe для загрузки PDF: variable_name={variable_name}, id={id}")
    return await iframe_upload(request, "pdf", variable_name, id)


@router.get("/iframe_upload_excel/{variable_name}")
async def upload_excel_iframe(request: Request, variable_name: str, id: str = None):
    logger.info(f"[UPLOAD_API] Запрос iframe для загрузки Excel: variable_name={variable_name}, id={id}")
    return await iframe_upload(request, "excel", variable_name, id)


@router.get("/iframe_upload_file/{variable_name}")
async def upload_file_iframe(request: Request, variable_name: str, id: str = None):
    logger.info(f"[UPLOAD_API] Запрос iframe для загрузки файла: variable_name={variable_name}, id={id}")
    return await iframe_upload(request, "file", variable_name, id)

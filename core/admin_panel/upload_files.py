from fastapi import APIRouter, File, Form, Request, UploadFile
from fastapi.responses import JSONResponse
from loguru import logger

from core.admin_panel.upload_files_helper import FileUploadHandler

router = APIRouter()


@router.post("/upload")
async def universal_upload(
    request: Request,
    file: UploadFile = File(...),
    entity_type: str = Form(None),
    entity_id: str = Form(None),
):
    """
    Универсальный эндпоинт для загрузки файлов, инициируемой JS-компонентом.

    Принимает файл и метаданные (тип и ID сущности) из FormData.
    Сохраняет файл и обновляет соответствующую сущность в БД.

    Args:
        request: Запрос FastAPI
        file: Загружаемый файл (из FormData)
        entity_type: Тип сущности ('instruction', 'document', 'commercial_offer', 'standard_form', 'legitimacy')
        entity_id: ID сущности (может быть 'new' или отсутствовать при создании)

    Returns:
        JSONResponse: Результат загрузки файла (status, url, message)
    """
    logger.info(
        f"[UPLOAD_API] Получен запрос на загрузку файла: {file.filename} [{file.content_type}], "
        f"размер: {file.size if hasattr(file, 'size') else 'Н/Д'}"
    )
    logger.debug(f"[UPLOAD_API] Параметры: entity_type='{entity_type}', entity_id='{entity_id}'")

    # Проверяем наличие обязательных параметров
    if not entity_type:
        logger.error("[UPLOAD_API] Ошибка: не указан 'entity_type' в запросе.")
        return JSONResponse(
            status_code=400,
            content={"status": "error", "message": "Не указан тип сущности (entity_type)."},
        )

    # Создаем обработчик и обрабатываем загрузку
    handler = FileUploadHandler(request)
    result = await handler.process_upload(file, entity_type, entity_id)

    if result.get("status") == "success":
        logger.success(f"[UPLOAD_API] Файл успешно загружен и обработан: {result.get('url')}")
        return JSONResponse(content=result)
    else:
        logger.error(f"[UPLOAD_API] Ошибка при обработке файла: {result.get('message')}")
        return JSONResponse(
            status_code=400,
            content=result,
        )

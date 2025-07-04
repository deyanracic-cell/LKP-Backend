from fastapi import APIRouter, File, Form, Request, UploadFile
from fastapi.responses import JSONResponse
from loguru import logger

from core.admin_panel.upload_files_helper import FileUploadHandler
from core.admin_panel.upload_helpers.enums import SourceType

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
        entity_type: Тип сущности ('instruction', 'document', 'commercial_offer', 'standard_form', 'banner')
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
        logger.warning("[UPLOAD_API] Не указан 'entity_type' в запросе.")
        # Просто сохраняем файл без привязки к сущности

    # Валидируем тип сущности
    valid_entity_types = [e.value for e in SourceType]
    if entity_type and entity_type not in valid_entity_types:
        logger.warning(f"[UPLOAD_API] Неподдерживаемый тип сущности: {entity_type}")
        logger.debug(f"[UPLOAD_API] Допустимые типы: {valid_entity_types}")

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


#
# @router.post("/upload-banner")
# async def upload_banner_file(
#     request: Request,
#     file: UploadFile = File(...),
#     banner_id: str = Form(None),
# ):
#     """
#     Специальный эндпоинт для загрузки файлов баннеров.
#     Только сохраняет файл и возвращает URL, без обновления модели Banner.
#
#     Args:
#         request: Запрос FastAPI
#         file: Загружаемый файл (из FormData)
#         banner_id: ID баннера
#
#     Returns:
#         JSONResponse: Результат загрузки файла (status, url, message)
#     """
#     logger.info(
#         f"[UPLOAD_BANNER] Получен запрос на загрузку файла баннера: {file.filename} [{file.content_type}], "
#         f"размер: {file.size if hasattr(file, 'size') else 'Н/Д'}"
#     )
#     logger.debug(f"[UPLOAD_BANNER] ID баннера: {banner_id}")
#
#     # Создаем обработчик и обрабатываем загрузку без обновления модели
#     handler = FileUploadHandler(request)
#     result = await handler.process_upload(file, SourceType.BANNER, banner_id)
#
#     if result.get("status") == "success":
#         logger.success(f"[UPLOAD_BANNER] Файл успешно загружен: {result.get('url')}")
#         # Добавляем информацию для frontend, что файл для баннера
#         result["banner_id"] = banner_id
#         return JSONResponse(content=result)
#     else:
#         logger.error(f"[UPLOAD_BANNER] Ошибка при загрузке файла: {result.get('message')}")
#         return JSONResponse(
#             status_code=400,
#             content=result,
#         )

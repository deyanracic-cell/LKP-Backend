import os

from fastapi import APIRouter, File, Request
from fastapi.templating import Jinja2Templates
from loguru import logger

from core.srv.config import DOCS_DIR, DOCS_URL, STATIC_DIR

templates = Jinja2Templates(directory=STATIC_DIR)
router = APIRouter()


# iframe загрузка изображения
@router.get("/iframe_upload_img/{variable_name}")
async def upload_img(request: Request, variable_name):
    return templates.TemplateResponse(
        "/admin/templates/main/upload_img.html", {"request": request, "variable_name": variable_name}
    )


# iframe загрузка документа
@router.get("/iframe_upload_pdf/{variable_name}")
async def upload_pdf(request: Request, variable_name):
    return templates.TemplateResponse(
        "/admin/templates/main/upload_pdf.html", {"request": request, "variable_name": variable_name}
    )


# iframe загрузка Excel-файла
@router.get("/iframe_upload_excel/{variable_name}")
async def upload_excel(request: Request, variable_name):
    return templates.TemplateResponse(
        "/admin/templates/main/upload_excel.html", {"request": request, "file_id": variable_name}
    )


@router.post("/upload_img/")
async def create_upload_files(request: Request, files: bytes = File(...)):
    current_file = request._form.get("files")
    file_name_list = current_file.content_type.split("/")
    if len(file_name_list) < 2:
        return {"resultCode": 1, "messages": "Неверное название файла. Не удалось получить тип файла."}

    file_type = file_name_list[-1]

    filename = current_file.filename
    filename_parts = filename.split(".")
    extension = filename_parts[-1]

    if file_type == "jpeg":
        type_ = ".jpg"
    elif file_type == "png":
        type_ = ".png"
    elif file_type == "pdf":
        type_ = ".pdf"
    elif extension in ("xlsx", "xls", "XLS", "XLSX"):
        type_ = f".{extension}"
    else:
        return {"resultCode": 1, "messages": "Неверный тип файла!"}

    rel_url = "/".join((DOCS_URL, filename))
    abs_url = os.environ["SERVER_URL"] + rel_url

    file_path = os.path.join(DOCS_DIR, filename)
    with open(file_path, "wb") as image:
        image.write(files)

    return {"resultCode": 0, "messages": [], "url": abs_url, "type": type_}


@router.post("/upload_excel")
async def upload_excel_file(request: Request, files: bytes = File(...)):
    try:
        current_file = request._form.get("files")

        filename = current_file.filename
        filename_parts = filename.split(".")
        extension = filename_parts[-1].lower()

        # Проверка расширения файла
        if extension.lower() not in ["xlsx", "xls"]:
            return {"status": "error", "message": "Неверный тип файла! Принимаются только файлы Excel (.xlsx, .xls)"}

        # Сохранение файла
        rel_url = "/".join((DOCS_URL, filename))
        abs_url = os.environ["SERVER_URL"] + rel_url
        file_path = os.path.join(DOCS_DIR, filename)

        with open(file_path, "wb") as excel_file:
            excel_file.write(files)

        return {"status": "success", "path": abs_url, "type": f".{extension}"}
    except Exception as e:
        logger.error(f"Ошибка при загрузке файла: {str(e)}")
        return {"status": "error", "message": f"Ошибка при загрузке файла: {str(e)}"}

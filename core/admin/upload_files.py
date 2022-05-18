import os
import uuid

from fastapi import APIRouter, File, Request
from fastapi.templating import Jinja2Templates

from core.srv.config import STATIC_DIR, MEDIA_DIR, MEDIA_URL, DOCS_URL, DOCS_DIR

templates = Jinja2Templates(directory=STATIC_DIR)
router = APIRouter()


# iframe загрузка изображения
@router.get('/iframe_upload_img/{variable_name}')
async def panel(request: Request, variable_name):
    return templates.TemplateResponse("/admin/templates/main/upload_img.html",
                                      {
                                          "request": request,
                                          "variable_name": variable_name
                                      })


# iframe загрузка документа
@router.get('/iframe_upload_pdf/{variable_name}')
async def panel(request: Request, variable_name):
    return templates.TemplateResponse("/admin/templates/main/upload_pdf.html",
                                      {
                                          "request": request,
                                          "variable_name": variable_name
                                      })


@router.post('/upload_img/')
async def create_upload_files(request: Request, files: bytes = File(...)):
    file_name_list = request._form.get('files').content_type.split('/')
    if len(file_name_list) < 2:
        return {'resultCode': 1, 'messages': 'Неверное название файла. Не удалось получить тип файла.'}

    file_type = file_name_list[-1]

    if file_type == 'jpeg':
        type_ = '.jpg'
    elif file_type == 'png':
        type_ = '.png'
    elif file_type == 'pdf':
        type_ = '.pdf'
    else:
        return {'resultCode': 1, 'messages': 'Неверный тип файла!'}

    # Уникальная ссылка
    filename = request._form.get('files').filename
    # filename = str(uuid.uuid4()) + type_

    rel_url = "/".join((DOCS_URL, filename))
    abs_url = os.environ['SERVER_URL'] + rel_url

    file_path = os.path.join(DOCS_DIR, filename)
    with open(file_path, 'wb') as image:
        image.write(files)

    return {'resultCode': 0, 'messages': [], 'url': abs_url, 'type': type_}

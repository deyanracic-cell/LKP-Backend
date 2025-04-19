from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from loguru import logger
from odmantic import ObjectId
from starlette.exceptions import HTTPException
from starlette.responses import RedirectResponse
from starlette.templating import Jinja2Templates

from core.admin_panel.upload_files_helper import FileUploadHandler
from core.api.apps.comm.containers import CommContainer
from core.api.apps.comm.service_v1 import CommService
from core.api.apps.form_supplier.models import CommercialOfferFile, StandardFormContract
from core.srv.config import PREFIX_ADMIN, TEMPLATES_DIR
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.post("/upload_file")
async def upload_file(
    request: Request,
    file: UploadFile = File(...),
    file_type: str = Form(None),
    entity_id: str = Form(None),
):
    """
    Эндпоинт для загрузки файлов в разделе registration

    Args:
        request: Запрос
        file: Загружаемый файл
        file_type: Тип файла ('commercial_offer' или 'standard_form')
        entity_id: ID сущности

    Returns:
        Dict: Результат загрузки файла
    """
    handler = FileUploadHandler(request)
    return await handler.process_upload(file, file_type, entity_id)


@router.get("/iframe_upload/{file_type}/{id}")
async def iframe_upload(request: Request, file_type: str, id: str):
    """
    Эндпоинт для отображения iframe загрузки файлов в разделе registration

    Args:
        request: Запрос
        file_type: Тип файла ('commercial_offer' или 'standard_form')
        id: ID сущности

    Returns:
        TemplateResponse: iframe для загрузки файлов
    """
    accept_types = "application/pdf"  # По умолчанию принимаем только PDF
    file_label = "PDF файл"

    # Определяем родительское поле для обновления
    parent_field_id = "file_template"

    # Выводим отладочную информацию
    logger.info(f"Iframe upload: file_type={file_type}, id={id}")

    return templates.TemplateResponse(
        "main/upload_file.html",
        {
            "request": request,
            "entity_type": file_type,
            "entity_id": id,
            "variable_name": "file_template",
            "file_label": file_label,
            "file_type": "pdf",
            "accept_types": accept_types,
            "parent_field_id": parent_field_id,
            "upload_url": "/admin/registration/upload_file",
        },
    )


@router.get("/file_list")
async def files_get(request: Request):
    items = await engine.find(CommercialOfferFile)
    if len(items) == 0:
        items = [
            CommercialOfferFile(code="0", title="Прайс-лист", required=True),
            CommercialOfferFile(
                code="1",
                title="Свидетельство о государственной регистрации физического лица в качестве "
                "индивидуального предпринимателя (ОГРНИП)",
                required=True,
            ),
            CommercialOfferFile(
                code="2", title="Свидетельство о постановке на учёт в налоговом органе (ИНН)", required=True
            ),
            CommercialOfferFile(
                code="3", title="Паспорт индивидуального предпринимателя (2,3 и 5 страницы)", required=True
            ),
            CommercialOfferFile(
                code="4",
                title="Действующий договор аренды нежилого помещения / свидетельство о праве собственности на "
                "нежилое помещение (на офис, стоимость по договору можно ретушировать)",
                required=True,
            ),
            CommercialOfferFile(code="5", title="Банковские реквизиты поставщика по форме банка", required=True),
            CommercialOfferFile(
                code="6",
                title="Действующая лицензия на продажу алкогольной продукции (обязателен к предоставлению, "
                "если стоит галка в поле «Наличие алкогольной лицензии» - да)",
                required=False,
            ),
            CommercialOfferFile(
                code="7",
                title="Документы, подтверждающие статус официального дистрибьютора от производителя, "
                "если поставщик не является производителем",
                required=True,
            ),
            CommercialOfferFile(
                code="8",
                title="Доверенность на лицо, подписывающее договор (если договор подписывает не Директор юр.лица)",
                required=True,
            ),
            CommercialOfferFile(
                code="9",
                title="Декларация по НДС за последний период / Письмо-подтверждение о системе налогообложения "
                "Поставщика от ФНС",
                required=True,
            ),
            CommercialOfferFile(
                code="10",
                title="Действующий договор аренды нежилого помещения / свидетельство о праве собственности на нежилое "
                "помещение (на складские / производственные помещения, стоимость по договору можно ретушировать)",
                required=False,
            ),
        ]
        await engine.save_all(items)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse(
        "registration/file_list.html", {"request": request, "files": items, "user_auth": user_auth}
    )


@router.post("/file_list/{id}")
async def file_list(request: Request, id: str):
    form = await request.form()
    code = form.get("code")
    title = form.get("title")
    title_template = form.get("title_template")
    link_template = form.get("file_template")
    required = bool(form.get("required"))
    try:
        param = {"code": code}
        if id != "new":
            param["_id"] = {"$ne": ObjectId(id)}
        file_old = await engine.find_one(CommercialOfferFile, param)
        if file_old:
            raise HTTPException(400, detail=f"File {code} already exist")
        if id == "new":
            file = CommercialOfferFile(
                code=code, title=title, title_template=title_template, link_template=link_template, required=required
            )
        else:
            file = await engine.find_one(CommercialOfferFile, CommercialOfferFile.id == ObjectId(id))
            if file is None:
                raise HTTPException(400, detail="File not found")
            file.code = code
            file.title = title
            file.title_template = title_template
            file.link_template = link_template
            file.required = required
        await engine.save(file)

        return RedirectResponse(f"{PREFIX_ADMIN}/registration/file_list", status_code=303)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to add data: {e}")


@router.get("/file_list/{id}")
async def file_get(request: Request, id: str):
    item = None
    if id != "new":
        item = await engine.find_one(CommercialOfferFile, CommercialOfferFile.id == ObjectId(id))
    user_auth = await get_item_user(request)
    return templates.TemplateResponse(
        "registration/file.html", {"request": request, "data": item, "user_auth": user_auth}
    )


@router.get("/file-delete/{id}")
async def instruction_delete(request: Request, id: str):
    try:
        file = await engine.find_one(CommercialOfferFile, CommercialOfferFile.id == ObjectId(id))
        if file is None:
            raise HTTPException(400, detail="File not found")
        await engine.delete(file)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to instruction delete: {e}")

    return RedirectResponse(f"{PREFIX_ADMIN}/registration/file_list")


@router.get("/standard_forms")
async def standard_forms_get(request: Request):
    items = await engine.find(StandardFormContract)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse(
        "registration/standard_forms.html", {"request": request, "forms": items, "user_auth": user_auth}
    )


@router.post("/standard_forms/{id}")
async def standard_form_post(request: Request, id: str):
    form = await request.form()
    title = form.get("title")
    link_template = form.get("file_template")
    segments = form.getlist("segments")
    try:
        if id == "new":
            file = StandardFormContract(title=title, link=link_template, segments=segments)
        else:
            file = await engine.find_one(StandardFormContract, StandardFormContract.id == ObjectId(id))
            if file is None:
                raise HTTPException(400, detail="File not found")
            file.title = title
            file.link = link_template
            file.segments = segments
        await engine.save(file)

        return RedirectResponse(f"{PREFIX_ADMIN}/registration/standard_forms", status_code=303)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to add data: {e}")


@router.get("/standard_forms/{id}")
@inject
async def standard_form_get(
    request: Request, id: str, service: CommService = Depends(Provide[CommContainer.comm_service])
):
    item = None
    if id != "new":
        item = await engine.find_one(StandardFormContract, StandardFormContract.id == ObjectId(id))
    data = await service.get_wares_groups()
    list_of_list = list(map(lambda role_cache: role_cache["segments"], data))
    unique_segments = list(set([x for lst in list_of_list for x in lst]))
    unique_segments.sort(key=lambda x: int(x))
    user_auth = await get_item_user(request)
    return templates.TemplateResponse(
        "registration/standard_form.html",
        {"request": request, "data": item, "segments": unique_segments, "user_auth": user_auth},
    )


@router.get("/standard-form-delete/{id}")
async def standard_form_delete(request: Request, id: str):
    try:
        file = await engine.find_one(StandardFormContract, StandardFormContract.id == ObjectId(id))
        if file is None:
            raise HTTPException(400, detail="File not found")
        await engine.delete(file)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to instruction delete: {e}")

    return RedirectResponse(f"{PREFIX_ADMIN}/registration/standard_forms")

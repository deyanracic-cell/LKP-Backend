from datetime import datetime

from fastapi import APIRouter, Request
from odmantic import ObjectId
from starlette.exceptions import HTTPException
from starlette.responses import RedirectResponse
from starlette.templating import Jinja2Templates

from core.api.apps.auth.models import User
from core.base.models import Legitimacy
from core.srv.config import PREFIX_ADMIN, TEMPLATES_DIR
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get("/")
async def legitimacy_get(request: Request):
    items = await engine.find(Legitimacy, sort=Legitimacy.priority.asc())
    user_auth = await get_item_user(request)
    return templates.TemplateResponse(
        "legitimacy.html", {"request": request, "legitimacy": items, "user_auth": user_auth}
    )


@router.post("/{id}")
async def legitimacy_post(request: Request, id: str):
    form = await request.form()
    name = form.get("name")
    if id == "new":
        legitimacy = Legitimacy(name=name, date=datetime.now())
    else:
        legitimacy = await engine.find_one(Legitimacy, Legitimacy.id == ObjectId(id))
    innerHTML = form.get("innerHTML")
    priority = form.get("priority")
    disabled = form.get("disabled")
    legitimacy_file = form.get("legitimacy_file")
    try:
        if legitimacy is None:
            raise HTTPException(400, detail="Legitimacy not found")

        legitimacy.name = name
        legitimacy.priority = priority
        legitimacy.innerHTML = innerHTML
        legitimacy.date = datetime.now()
        legitimacy.enabled = not disabled

        if legitimacy_file:
            legitimacy.file_path = legitimacy_file

        await engine.save(legitimacy)

        return RedirectResponse(f"{PREFIX_ADMIN}/legitimacy", status_code=303)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=str(e))


@router.get("/{id}")
async def legitimacy_edit(request: Request, id: str):
    item = None
    if id != "new":
        item = await engine.find_one(Legitimacy, Legitimacy.id == ObjectId(id))
    user_auth = await get_item_user(request)
    return templates.TemplateResponse(
        "legitimacy_edit.html", {"request": request, "data": item, "user_auth": user_auth}
    )


@router.get("/legitimacy-delete/{id}")
async def legitimacy_delete(request: Request, id: str):
    try:
        legitimacy = await engine.find_one(Legitimacy, Legitimacy.id == ObjectId(id))
        if legitimacy is None:
            raise HTTPException(404, detail="Legitimacy not found")

        # Дальше костыль для обновления юзеров, у которых был
        collection = engine.get_collection(User)
        users = await collection.aggregate([{"$match": {"chk_legitimacy.id": id}}]).to_list(length=None)

        for user in users:
            user = User.parse_doc(user)
            for i in user.chk_legitimacy:
                if i["id"] == id:
                    user.chk_legitimacy.remove(i)
            await engine.save(user)
        await engine.delete(legitimacy)
    except Exception as e:
        raise HTTPException(400, detail=str(e))

    return RedirectResponse(f"{PREFIX_ADMIN}/legitimacy")


@router.post("/{legitimacy_id}/attachment/delete")
async def legitimacy_attachment_delete(request: Request, legitimacy_id: str):
    """
    Удаляет конкретное вложение из легитимности по индексу

    Args:
        legitimacy_id: ID легитимности

    Form data:
        attachment_index: Индекс вложения в массиве attachments
    """
    try:
        form = await request.form()
        attachment_index = int(form.get("attachment_index", -1))

        legitimacy = await engine.find_one(Legitimacy, Legitimacy.id == ObjectId(legitimacy_id))
        if legitimacy is None:
            raise HTTPException(404, detail="Legitimacy not found")

        if legitimacy.attachments and 0 <= attachment_index < len(legitimacy.attachments):
            deleted_file = legitimacy.attachments.pop(attachment_index)
            await engine.save(legitimacy)
            return {"status": "success", "message": f"Файл {deleted_file.get('file_name', '')} удален"}
        else:
            raise HTTPException(400, detail="Invalid attachment index")

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to delete attachment: {str(e)}")


@router.delete("/{legitimacy_id}/attachment/{attachment_index}")
async def legitimacy_attachment_delete_rest(request: Request, legitimacy_id: str, attachment_index: int):
    """
    Эндпоинт для удаления вложения (DELETE метод)

    Args:
        legitimacy_id: ID легитимности
        attachment_index: Индекс вложения в массиве
    """
    from core.admin_panel.upload_files_helper import FileUploadHandler

    try:
        legitimacy = await engine.find_one(Legitimacy, Legitimacy.id == ObjectId(legitimacy_id))
        if legitimacy is None:
            raise HTTPException(404, detail="Legitimacy not found")

        if legitimacy.attachments and 0 <= attachment_index < len(legitimacy.attachments):
            deleted_file = legitimacy.attachments.pop(attachment_index)
            file_url = deleted_file.get("file_url", "")
            file_name = deleted_file.get("file_name", "")

            # Сохраняем изменения в БД
            await engine.save(legitimacy)

            # Удаляем файл с диска
            if file_url:
                file_deleted = FileUploadHandler.delete_file_from_disk(file_url)
                if file_deleted:
                    return {
                        "status": "success",
                        "message": f"Файл {file_name} удален из БД и с диска",
                    }
                else:
                    return {
                        "status": "success",
                        "message": f"Файл {file_name} удален из БД, но не удалось удалить с диска",
                    }
            else:
                return {"status": "success", "message": f"Файл {file_name} удален из БД"}
        else:
            raise HTTPException(400, detail="Invalid attachment index")

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to delete attachment: {str(e)}")

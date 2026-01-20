from datetime import datetime

from fastapi import APIRouter, Request
from odmantic import ObjectId
from starlette.exceptions import HTTPException
from starlette.responses import RedirectResponse
from starlette.templating import Jinja2Templates

from core.base.models import Politics
from core.srv.config import PREFIX_ADMIN, TEMPLATES_DIR
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get("/")
async def politics_get(request: Request):
    """
    Получает список всех политик компании.

    Args:
        request: Объект запроса FastAPI

    Returns:
        TemplateResponse: Отрендеренный шаблон со списком политик
    """
    items = await engine.find(Politics, sort=Politics.date.desc())
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("politics.html", {"request": request, "politics": items, "user_auth": user_auth})


@router.post("/{id}")
async def politics_post(request: Request, id: str):
    """
    Создает новую политику или обновляет существующую.

    Args:
        request: Объект запроса FastAPI
        id: ID политики или "new" для создания новой

    Returns:
        RedirectResponse: Перенаправление на список политик

    Raises:
        HTTPException: При ошибке валидации или сохранения
    """
    form = await request.form()
    title = form.get("title")
    if id == "new":
        politics = Politics(title=title, date=datetime.now())
    else:
        politics = await engine.find_one(Politics, Politics.id == ObjectId(id))

    innerHTML = form.get("innerHTML")
    disabled = form.get("disabled")

    try:
        if politics is None:
            raise HTTPException(400, detail="Politics not found")

        politics.title = title
        politics.innerHTML = innerHTML
        politics.date = datetime.now()
        politics.enabled = not disabled

        await engine.save(politics)

        return RedirectResponse(f"{PREFIX_ADMIN}/politics", status_code=303)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=str(e))


@router.get("/{id}")
async def politics_edit(request: Request, id: str):
    """
    Открывает форму редактирования политики.

    Args:
        request: Объект запроса FastAPI
        id: ID политики или "new" для создания новой

    Returns:
        TemplateResponse: Отрендеренный шаблон формы редактирования
    """
    item = None
    if id != "new":
        item = await engine.find_one(Politics, Politics.id == ObjectId(id))
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("politics_edit.html", {"request": request, "data": item, "user_auth": user_auth})


@router.get("/politics-delete/{id}")
async def politics_delete(request: Request, id: str):
    """
    Удаляет политику по ID.

    Args:
        request: Объект запроса FastAPI
        id: ID политики для удаления

    Returns:
        RedirectResponse: Перенаправление на список политик

    Raises:
        HTTPException: При ошибке удаления или если политика не найдена
    """
    try:
        politics = await engine.find_one(Politics, Politics.id == ObjectId(id))
        if politics is None:
            raise HTTPException(404, detail="Politics not found")

        await engine.delete(politics)
    except Exception as e:
        raise HTTPException(400, detail=str(e))

    return RedirectResponse(f"{PREFIX_ADMIN}/politics")


@router.post("/{politics_id}/attachment/delete")
async def politics_attachment_delete(request: Request, politics_id: str):
    """
    Удаляет конкретное вложение из политики по индексу.

    Args:
        request: Объект запроса FastAPI
        politics_id: ID политики

    Form data:
        attachment_index: Индекс вложения в массиве attachments

    Returns:
        Dict: Результат операции удаления

    Raises:
        HTTPException: При ошибке удаления или невалидном индексе
    """
    try:
        form = await request.form()
        attachment_index = int(form.get("attachment_index", -1))

        politics = await engine.find_one(Politics, Politics.id == ObjectId(politics_id))
        if politics is None:
            raise HTTPException(404, detail="Politics not found")

        if politics.attachments and 0 <= attachment_index < len(politics.attachments):
            deleted_file = politics.attachments.pop(attachment_index)
            await engine.save(politics)
            return {
                "status": "success",
                "message": f"Файл {deleted_file.get('file_name', '')} удален",
            }
        else:
            raise HTTPException(400, detail="Invalid attachment index")

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to delete attachment: {str(e)}")


@router.delete("/{politics_id}/attachment/{attachment_index}")
async def politics_attachment_delete_rest(request: Request, politics_id: str, attachment_index: int):
    """
    Эндпоинт для удаления вложения (DELETE метод).

    Args:
        request: Объект запроса FastAPI
        politics_id: ID политики
        attachment_index: Индекс вложения в массиве

    Returns:
        Dict: Результат операции удаления

    Raises:
        HTTPException: При ошибке удаления или невалидном индексе
    """
    from core.admin_panel.upload_files_helper import FileUploadHandler

    try:
        politics = await engine.find_one(Politics, Politics.id == ObjectId(politics_id))
        if politics is None:
            raise HTTPException(404, detail="Politics not found")

        if politics.attachments and 0 <= attachment_index < len(politics.attachments):
            deleted_file = politics.attachments.pop(attachment_index)
            file_url = deleted_file.get("file_url", "")
            file_name = deleted_file.get("file_name", "")

            # Сохраняем изменения в БД
            await engine.save(politics)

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

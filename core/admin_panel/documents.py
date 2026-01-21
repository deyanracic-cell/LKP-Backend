from fastapi import APIRouter, Request
from starlette.exceptions import HTTPException
from starlette.responses import RedirectResponse
from starlette.templating import Jinja2Templates

from core.api.apps.documents.models import Documents
from core.srv.config import PREFIX_ADMIN, TEMPLATES_DIR
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get("/")
async def documents_get(request: Request):
    items = await engine.find(Documents)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse(
        "documents.html", {"request": request, "documents": items, "user_auth": user_auth}
    )


async def new_id():
    count = await engine.count(Documents)
    if count is None:
        return "1"
    else:
        return str(count + 1)


@router.post("/{id}")
async def document_post(request: Request, id: str):
    document = await engine.find_one(Documents, Documents.id == id)
    form = await request.form()
    # name = form.get('name')
    title = form.get("title")
    code = form.get("code")
    innerHTML = form.get("innerHTML")
    disabled = form.get("disabled")
    document_file = form.get("document_file")
    try:
        if document is None:
            if id == "new":
                document = Documents(id=await new_id(), code=code, title=title)
            else:
                raise HTTPException(400, detail="Documents not found")

        # document.name = name
        document.title = title
        document.code = code
        document.innerHTML = innerHTML
        document.enabled = not disabled

        # Сохраняем путь к файлу, если он указан
        if document_file:
            document.file_path = document_file

        await engine.save(document)

        return RedirectResponse(f"{PREFIX_ADMIN}/documents", status_code=303)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to add data: {e}")


@router.get("/{id}")
async def document_get(request: Request, id: str):
    item = await engine.find_one(Documents, Documents.id == id)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("document.html", {"request": request, "data": item, "user_auth": user_auth})


@router.get("/document-delete/{id}")
async def document_delete(request: Request, id: str):
    """Удаляет документ полностью (запись из БД и файл с диска)"""
    from core.admin_panel.upload_files_helper import FileUploadHandler

    try:
        document = await engine.find_one(Documents, Documents.id == id)
        if document is None:
            raise HTTPException(400, detail="Documents not found")

        # Удаляем файл с диска, если он есть
        if document.file_path:
            FileUploadHandler.delete_file_from_disk(document.file_path)

        await engine.delete(document)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to document delete: {e}")

    return RedirectResponse(f"{PREFIX_ADMIN}/documents")


@router.delete("/{id}/file")
async def document_file_delete(request: Request, id: str):
    """Удаляет ТОЛЬКО файл документа (очищает file_path и удаляет файл с диска)"""
    from core.admin_panel.upload_files_helper import FileUploadHandler

    try:
        document = await engine.find_one(Documents, Documents.id == id)
        if document is None:
            raise HTTPException(404, detail="Document not found")

        file_path = document.file_path
        if not file_path:
            return {"status": "success", "message": "У документа нет прикрепленного файла"}

        # Очищаем поле в БД
        document.file_path = ""
        await engine.save(document)

        # Удаляем файл с диска
        file_deleted = FileUploadHandler.delete_file_from_disk(file_path)

        if file_deleted:
            return {"status": "success", "message": "Файл успешно удален"}
        else:
            return {
                "status": "success",
                "message": "Поле file_path очищено, но файл не удалось удалить с диска",
            }

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to delete file: {str(e)}")


@router.post("/{document_id}/attachment/delete")
async def document_attachment_delete(request: Request, document_id: str):
    """
    Удаляет конкретное вложение из документа по индексу.

    Args:
        request: Объект запроса FastAPI
        document_id: ID документа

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

        document = await engine.find_one(Documents, Documents.id == document_id)
        if document is None:
            raise HTTPException(404, detail="Document not found")

        if document.attachments and 0 <= attachment_index < len(document.attachments):
            deleted_file = document.attachments.pop(attachment_index)
            await engine.save(document)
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


@router.delete("/{document_id}/attachment/{attachment_index}")
async def document_attachment_delete_rest(request: Request, document_id: str, attachment_index: int):
    """
    Эндпоинт для удаления вложения (DELETE метод).

    Args:
        request: Объект запроса FastAPI
        document_id: ID документа
        attachment_index: Индекс вложения в массиве

    Returns:
        Dict: Результат операции удаления

    Raises:
        HTTPException: При ошибке удаления или невалидном индексе
    """
    from core.admin_panel.upload_files_helper import FileUploadHandler

    try:
        document = await engine.find_one(Documents, Documents.id == document_id)
        if document is None:
            raise HTTPException(404, detail="Document not found")

        if document.attachments and 0 <= attachment_index < len(document.attachments):
            deleted_file = document.attachments.pop(attachment_index)
            file_url = deleted_file.get("file_url", "")
            file_name = deleted_file.get("file_name", "")

            # Сохраняем изменения в БД
            await engine.save(document)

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

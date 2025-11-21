from fastapi import APIRouter, Request
from loguru import logger
from starlette.exceptions import HTTPException
from starlette.responses import RedirectResponse
from starlette.templating import Jinja2Templates

from core.api.apps.instructions.models import Instructions
from core.srv.config import PREFIX_ADMIN, TEMPLATES_DIR
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get("/")
async def instructions_get(request: Request):
    items = await engine.find(Instructions)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse(
        "instructions.html", {"request": request, "instructions": items, "user_auth": user_auth}
    )


async def new_id():
    logger.debug("Генерация нового ID для инструкции")
    last_instructions = await engine.find_one(Instructions, sort=Instructions.id.desc())
    if last_instructions is None:
        logger.info("Инструкции не найдены, возвращаем ID=1")
        return "1"
    else:
        new_id = str(int(last_instructions.id) + 1)
        logger.info(f"Сгенерирован новый ID: {new_id}")
        return new_id


@router.post("/{id}")
async def instruction_post(request: Request, id: str):
    form = await request.form()
    router_name = form.get("router")
    title = form.get("title")
    path = form.get("instruction")
    disabled = form.get("disabled")
    try:
        param = {"router": router_name, "enabled": True}
        if id != "new":
            param["_id"] = {"$ne": id}
        instruction_old = await engine.find_one(Instructions, param)
        if instruction_old:
            logger.error(f"Instruction {router_name} already exist")
            raise HTTPException(400, detail=f"Instruction {router_name} already exist")
        if id == "new":
            instruction = Instructions(
                id=await new_id(), router=router_name, title=title, path=path, enabled=not disabled
            )
        else:
            instruction = await engine.find_one(Instructions, Instructions.id == id)
            if instruction is None:
                raise HTTPException(400, detail="Instruction not found")
            instruction.router = router_name
            instruction.title = title
            instruction.path = path
            instruction.enabled = not disabled
        await engine.save(instruction)

        return RedirectResponse(f"{PREFIX_ADMIN}/instructions", status_code=303)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to add data: {e}")


@router.get("/{id}")
async def instruction_get(request: Request, id: str):
    item = await engine.find_one(Instructions, Instructions.id == id)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("instruction.html", {"request": request, "data": item, "user_auth": user_auth})


@router.get("/instruction-delete/{id}")
async def instruction_delete(request: Request, id: str):
    """Удаляет инструкцию полностью (запись из БД и файл с диска)"""
    from core.admin_panel.upload_files_helper import FileUploadHandler

    try:
        instruction = await engine.find_one(Instructions, Instructions.id == id)
        if instruction is None:
            raise HTTPException(400, detail="Instructions not found")

        # Удаляем файл с диска, если он есть
        if instruction.path:
            FileUploadHandler.delete_file_from_disk(instruction.path)

        await engine.delete(instruction)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to instruction delete: {e}")

    return RedirectResponse(f"{PREFIX_ADMIN}/instructions")


@router.delete("/{id}/file")
async def instruction_file_delete(request: Request, id: str):
    """Удаляет ТОЛЬКО файл инструкции (очищает path и удаляет файл с диска)"""
    from core.admin_panel.upload_files_helper import FileUploadHandler

    try:
        instruction = await engine.find_one(Instructions, Instructions.id == id)
        if instruction is None:
            raise HTTPException(404, detail="Instruction not found")

        file_path = instruction.path
        if not file_path:
            return {"status": "success", "message": "У инструкции нет прикрепленного файла"}

        # Очищаем поле в БД
        instruction.path = ""
        await engine.save(instruction)

        # Удаляем файл с диска
        file_deleted = FileUploadHandler.delete_file_from_disk(file_path)

        if file_deleted:
            return {"status": "success", "message": "Файл успешно удален"}
        else:
            return {
                "status": "success",
                "message": "Поле path очищено, но файл не удалось удалить с диска",
            }

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to delete file: {str(e)}")

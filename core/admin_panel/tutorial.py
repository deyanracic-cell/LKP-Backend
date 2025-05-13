from fastapi import APIRouter, Request
from starlette.exceptions import HTTPException
from starlette.responses import RedirectResponse
from starlette.templating import Jinja2Templates

from core.api.apps.tutorials.models import Tutorial
from core.srv.config import PREFIX_ADMIN, TEMPLATES_DIR
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get("/")
async def tutorials_get(request: Request):
    user_auth = await get_item_user(request)

    items = await engine.find(Tutorial)

    return templates.TemplateResponse(
        "tutorials.html",
        {
            "request": request,
            "tutorials": items,
            "user_auth": user_auth,
        },
    )


async def new_id():
    last_tutorials = await engine.find_one(Tutorial, sort=Tutorial.id.desc())
    if last_tutorials is None:
        return "1"
    else:
        return str(int(last_tutorials.id) + 1)


@router.post("/{id}")
async def tutorial_post(request: Request, id: str):
    tutorial = await engine.find_one(Tutorial, Tutorial.id == id)
    form = await request.form()

    title = form.get("title")
    url = form.get("url")

    try:
        if tutorial is None:
            if id == "new":
                tutorial = Tutorial(id=await new_id(), title=title, url=url)
            else:
                raise HTTPException(400, detail="Banner not found")

        tutorial.title = title
        tutorial.url = url

        await engine.save(tutorial)

        return RedirectResponse(f"{PREFIX_ADMIN}/tutorials", status_code=303)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to add data: {e}")


@router.get("/{id}")
async def tutorial_get(request: Request, id: str):
    item = await engine.find_one(Tutorial, Tutorial.id == id)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("tutorial.html", {"request": request, "data": item, "user_auth": user_auth})


@router.get("/tutorial-delete/{id}")
async def banners_delete(request: Request, id: str):
    try:
        tutorial = await engine.find_one(Tutorial, Tutorial.id == id)
        if tutorial is None:
            raise HTTPException(400, detail="Banner not found")
        await engine.delete(tutorial)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to tutorial delete: {e}")

    return RedirectResponse(f"{PREFIX_ADMIN}/tutorials")

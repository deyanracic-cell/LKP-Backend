from fastapi import APIRouter, Request
from odmantic import ObjectId
from starlette.exceptions import HTTPException
from starlette.responses import RedirectResponse
from starlette.templating import Jinja2Templates

from core.api.apps.auth.models import Role
from core.api.apps.banners.models import Banner
from core.srv.config import PREFIX_ADMIN, TEMPLATES_DIR
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get("/")
async def banners_get(request: Request):
    user_auth = await get_item_user(request)

    pipeline = [
        {"$lookup": {"from": "role", "localField": "roles", "foreignField": "_id", "as": "role_details"}},
        {
            "$addFields": {
                "role_names": {"$map": {"input": "$role_details", "as": "role", "in": "$$role.name"}},
                "roles": {"$map": {"input": "$roles", "as": "role_id", "in": {"$toString": "$$role_id"}}},
            }
        },
        {"$project": {"role_details": 0}},
        {"$sort": {"priority": 1}},
    ]

    items = await engine.database.banner.aggregate(pipeline).to_list(length=None)

    return templates.TemplateResponse(
        "banners.html",
        {
            "request": request,
            "banners": items,
            "user_auth": user_auth,
        },
    )


async def new_id():
    last_banners = await engine.find_one(Banner, sort=Banner.id.desc())
    if last_banners is None:
        return "1"
    else:
        return str(int(last_banners.id) + 1)


@router.post("/{id}")
async def banner_post(request: Request, id: str):
    banner = await engine.find_one(Banner, Banner.id == id)
    form = await request.form()

    name = form.get("name")
    title = form.get("title")
    priority = form.get("priority")
    innerHTML = form.get("innerHTML")
    disabled = form.get("disabled")

    roles = form.getlist("roles") or []  # это список строк

    try:
        if banner is None:
            if id == "new":
                banner = Banner(id=await new_id(), name=name, title=title)
            else:
                raise HTTPException(400, detail="Banner not found")

        banner.name = name
        banner.title = title
        banner.priority = priority
        banner.innerHTML = innerHTML
        banner.enabled = not disabled
        banner.roles = [ObjectId(rid) for rid in roles]

        await engine.save(banner)

        return RedirectResponse(f"{PREFIX_ADMIN}/banners", status_code=303)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to add data: {e}")


@router.get("/{id}")
async def banner_get(request: Request, id: str):
    item = await engine.find_one(Banner, Banner.id == id)
    user_auth = await get_item_user(request)
    roles = await engine.find(Role)
    role_ids = [id for id in item.roles] if item else []
    return templates.TemplateResponse(
        "banner.html", {"request": request, "data": item, "user_auth": user_auth, "roles": roles, "role_ids": role_ids}
    )


@router.get("/banner-delete/{id}")
async def banners_delete(request: Request, id: str):
    try:
        banner = await engine.find_one(Banner, Banner.id == id)
        if banner is None:
            raise HTTPException(400, detail="Banner not found")
        await engine.delete(banner)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Failed to banner delete: {e}")

    return RedirectResponse(f"{PREFIX_ADMIN}/banners")

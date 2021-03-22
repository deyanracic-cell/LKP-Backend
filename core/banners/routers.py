import os

from fastapi import APIRouter,  HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from odmantic import ObjectId
from core.srv.config import CONTENT_DIR

from ..banners.models import Banner, BannerSettings
from ..srv.db.mongodb import engine


dir = os.path.join(str(CONTENT_DIR), 'banners')
router = APIRouter()

@router.post('/banner')
async def banner_post(request: Request):
    form = await request.form()
    try:
        roles_list = []
        for i in form._list[2:]:
            role = await engine.find_one(Role, Role.id == ObjectId(i[1]))
            roles_list.append(role.id)

        banner = Banner()
        await engine.save(banner)
        return RedirectResponse(request.url.path, status_code=303)

    except Exception as e:
        print("Failed to add data.")
        print(e)
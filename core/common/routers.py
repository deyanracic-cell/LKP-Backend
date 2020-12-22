from fastapi import APIRouter, Body, Request, Header
from starlette.exceptions import HTTPException
from ..srv.db.mongodb import engine
from core.auth.models import User, UserInLogin
from fastapi.responses import HTMLResponse, RedirectResponse

router = APIRouter()


@router.get("/segments", tags=["authentication"])
async def get_segments(request: Request):
    try:
        token = request.headers['token']
        user = await engine.find_one(User, User.access_token == token)


        return dict({'login': user.login, 'access_token': user.access_token})
    except KeyError:
        raise HTTPException(status_code=401, detail="Не авторизованный пользователь")


@router.get("/test")
async def get_segments(request: Request):
    return RedirectResponse('http://rn-or09.samberi.com/lkp/hs/api/undersupplyTableComposition/224/%D0%9D%D0%B5%D0%B4%D0%BE%D0%BF%D0%BE%D1%81%D1%82%D0%B0%D0%B2%D0%BA%D0%B0/')
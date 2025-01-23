from fastapi import APIRouter, FastAPI, Request

from core.api.apps.auth.models import User
from core.srv.config import API_VERSION
from core.srv.func.func import PermissionUtils

router = APIRouter()


@router.get("/access")
@PermissionUtils.permission("user_add", "GET")
async def access(request: Request, user: User = None):
    return True


def register(app: FastAPI):
    """
    Функция, которая добавляет роутер
    """
    app.include_router(router, prefix=f"{API_VERSION}/user_add", tags=["user_add"])

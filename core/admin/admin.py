from fastapi import APIRouter
from fastapi.templating import Jinja2Templates
from core.srv.apps.auth.models import Role
from core.srv.config import TEMPLATES_DIR
from core.srv.db.mongodb import engine


templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get('/role_list')
async def roles_list():
    """
    Список ролей
    """
    return await engine.find(Role)

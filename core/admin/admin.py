import os
from fastapi import APIRouter
from fastapi.templating import Jinja2Templates
from core.auth.models import Role
from core.srv.config import ROOT_DIR
from core.srv.db.mongodb import engine

# TODO: Сделать общую функцию для моделей
dir = os.path.join(str(ROOT_DIR), 'core', 'admin', 'static', 'templates')
templates = Jinja2Templates(directory=dir)
router = APIRouter()


@router.get('/role_list')
async def roles_list():
    """
    Список ролей
    """
    return await engine.find(Role)
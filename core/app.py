"""
Модуль, отвечающий за приложение. Здесь собирается приложение из множества компонентов
"""
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from core.auth import routers as auth_router
from core.comm.routers import router as comm_router
from core.undersupply.routs import router as undersupply_router
from core.banners.routers import router as banner_router
from core.promo.routs import router as promo_router
from core.srv.app_log import AppLog
from core.srv.config import ALLOWED_HOSTS, PROJECT_NAME, API_VERSION
from core.srv.git.git import router as git_router
from core.srv.security.dependencies import verify_token_header
from core.srv.config import ROOT_DIR
from fastapi.staticfiles import StaticFiles
from core.admin import include_admin_routes
from core.srv.jobs import Jobs


app = FastAPI(title=PROJECT_NAME, debug=False)
app.mount("/static", StaticFiles(directory=f'{str(ROOT_DIR)}/static'), name="static")
AppLog(app)
Jobs(app)

if not ALLOWED_HOSTS:
    ALLOWED_HOSTS = ["*"]
app.add_middleware(
    SessionMiddleware, secret_key="SECRET_KEY"
)

origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

"""
Подключаем роуты из разных частей к приложению, навешиваем на них проверки, префиксы.
"""
app.include_router(auth_router.router, prefix=f'/auth', tags=['auth'])
app.include_router(git_router, prefix=f'/git', tags=["git"])
app.include_router(comm_router, prefix=f'/comm', tags=["comm"], dependencies=[Depends(verify_token_header)])
app.include_router(undersupply_router, prefix=f'{API_VERSION}/undersupply', tags=["undersupply"], dependencies=[Depends(verify_token_header)])
app.include_router(banner_router, prefix=f'{API_VERSION}/banners', tags=['banners'])
app.include_router(promo_router, prefix=f'{API_VERSION}/promo', tags=['promo'], dependencies=[Depends(verify_token_header)])
include_admin_routes(app)

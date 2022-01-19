"""
Модуль, отвечающий за приложение. Здесь собирается приложение из множества компонентов
"""
from fastapi import Depends, FastAPI
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from starlette.responses import JSONResponse
from core.admin.start import router as start_router
from core.auth import routers as auth_router
from core.banners.routers import router as banner_router
from core.base.schemas.responses import ErrorResponseData
from core.comm.routers import router as comm_router
from core.promo.routers import router as promo_router
from core.srv.app_log import AppLog
from core.srv.config import ALLOWED_HOSTS, PROJECT_NAME, STATIC_URL, STATIC_DIR, MEDIA_DIR, MEDIA_URL, PREFIX_ADMIN
from core.srv.func.func import authorized_path_append
from core.srv.login_redirect import LoginRedirect
from core.srv.security.container.security import SecurityContainer
from core.srv.security.dependencies import verify_token_header
from core.undersupply.routs import router as undersupply_router
from core.scheduledelivery.routers import router as scheduledelivery_router
from core.user_handlers.routes import router as user_router
from core.srv.config import API_VERSION
from fastapi import Request, status

app = FastAPI(title=PROJECT_NAME, debug=False, redoc_url=None)
app.mount(STATIC_URL, StaticFiles(directory=STATIC_DIR), name="static")
app.mount(MEDIA_URL, StaticFiles(directory=MEDIA_DIR), name="media")
app_log = AppLog(app)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=jsonable_encoder(ErrorResponseData(result_сode=1, messages=[f"{exc.errors()[0].get('msg')}"])),
    )


@app.exception_handler(ValueError)
async def validation_exception_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=jsonable_encoder(ErrorResponseData(result_сode=1, messages=[f"{exc}"])),
    )


LoginRedirect(app)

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

containers = {
    "security_container": SecurityContainer()
              }

"""
Подключаем роуты из разных частей к приложению, навешиваем на них проверки, префиксы.
"""
app.include_router(auth_router.router, prefix=f'{API_VERSION}/auth', tags=['auth'])
app.include_router(comm_router, prefix=f'{API_VERSION}/comm', tags=["comm"],
                   dependencies=[Depends(verify_token_header)])
app.include_router(undersupply_router, prefix=f'{API_VERSION}/undersupply', tags=["undersupply"],
                   dependencies=[Depends(verify_token_header)])
app.include_router(banner_router, prefix=f'{API_VERSION}/banners', tags=['banners'])
app.include_router(promo_router, prefix=f'{API_VERSION}/promo', tags=['promo'],
                   dependencies=[Depends(verify_token_header)])
app.include_router(scheduledelivery_router, prefix=f'{API_VERSION}/schedule_delivery', tags=["schedule_delivery"],
                   dependencies=[Depends(verify_token_header)])
app.include_router(user_router, prefix=f'/user_handlers', tags=["user_handlers"],
                   dependencies=[Depends(verify_token_header)])
app.include_router(start_router, prefix=f'{PREFIX_ADMIN}')
authorized_path_append(app)

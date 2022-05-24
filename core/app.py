"""
Модуль, отвечающий за приложение. Здесь собирается приложение из множества компонентов
"""
from fastapi import FastAPI
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from starlette.responses import JSONResponse
from core.base.schemas.responses import ErrorResponseData
from core.srv.app_log import AppLog
from core.srv.apps.invoices.containers import InvoiceContainer
from core.srv.apps.scheduledelivery.containers import ScheduleDeliveryContainer
from core.srv.apps.undersupply.containers import UndersupplyContainer
from core.srv.config import ALLOWED_HOSTS, PROJECT_NAME, STATIC_URL, STATIC_DIR, MEDIA_DIR, MEDIA_URL, DOCS_URL, DOCS_DIR
from core.srv.func.func import authorized_path_append
from core.srv.login_redirect import LoginRedirect
from fastapi import Request, status
from core.srv.apps.routes import router as apps_router

app = FastAPI(title=PROJECT_NAME, debug=False, redoc_url=None)
app.mount(STATIC_URL, StaticFiles(directory=STATIC_DIR), name="static")
app.mount(MEDIA_URL, StaticFiles(directory=MEDIA_DIR), name="media")
app.mount(DOCS_URL, StaticFiles(directory=DOCS_DIR), name="docs")
app_log = AppLog(app)

invoice_container = InvoiceContainer()
app.container = invoice_container

undersupply_container = UndersupplyContainer()
app.container = undersupply_container

schedule_delivery_container = ScheduleDeliveryContainer()
app.container = schedule_delivery_container


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    error = exc.errors()[0]
    loc = ''
    if error.get('loc'):
        loc = ','.join(map(str, error.get('loc')))

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=jsonable_encoder(
            ErrorResponseData(result_сode=1, messages=[f"{error.get('msg')}; {error.get('type')}; {loc}"])),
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

app.include_router(apps_router)
authorized_path_append(app)

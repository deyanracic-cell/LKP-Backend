from fastapi import FastAPI, Depends
from core.srv.git.git import router as git_router
from core.admin import routers as admin_router
from core.auth import routers as auth_router
from core.comm.routers import router as comm_router
from core.mobile import routers as mobile_router
from core.srv.config import ALLOWED_HOSTS, PROJECT_NAME
from core.srv.security.dependencies import verify_token_cookie, verify_token_header
from starlette.middleware.sessions import SessionMiddleware
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title=PROJECT_NAME)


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


# app.add_exception_handler(HTTPException, http_error_handler)
# app.add_exception_handler(HTTP_422_UNPROCESSABLE_ENTITY, http_422_error_handler)

app.include_router(auth_router.router, prefix='/auth', tags=['auth'])
app.include_router(admin_router.router, prefix='/admin', tags=["admin"])
app.include_router(mobile_router.router, prefix='/mobile', tags=["mobile"], dependencies=[Depends(verify_token_header)])
app.include_router(git_router, prefix='/git', tags=["git"])
app.include_router(comm_router, prefix='/comm', tags=["comm"], dependencies=[Depends(verify_token_header)])



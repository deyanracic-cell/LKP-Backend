from fastapi import FastAPI, Depends, Request
from core.auth.models import Post
from core.srv.db.mongodb import engine
from core.srv.git.git import router as git_router
from core.admin import routers as admin_router
from core.auth import routers as auth_router
from core.comm.routers import router as comm_router
from core.mobile import routers as mobile_router
from core.srv.config import ALLOWED_HOSTS, PROJECT_NAME
from core.srv.security.dependencies import verify_token_cookie, verify_token_header
from starlette.middleware.sessions import SessionMiddleware
from fastapi.middleware.cors import CORSMiddleware
from .custom_logging import CustomizeLogger
from pathlib import Path
import logging
import ast


logger = logging.getLogger(__name__)

config_path = Path(__file__).with_name("logging_config.json")

def create_app() -> FastAPI:
    app = FastAPI(title=PROJECT_NAME, debug=False)
    # logger = CustomizeLogger.make_logger(config_path)
    # app.logger = logger

    return app


app = create_app()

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

"""
Тестовые методы, потом их убрать отсюда
"""
@app.get("/test")
async def get_test(request: Request):
    posts = await engine.find(Post)
    return {'resultCode': 0,
            'messages': '',
            'data': posts}


@app.post("/test")
async def post_test(request: Request):
    body = await request.body()
    print(body)
    body = body.decode('utf-8')
    print(body)
    content = ast.literal_eval(body)
    try:
        content = ast.literal_eval(body)
        post = Post(test=content['Test'], comment=content['Comment'])
        print(post)
        await engine.save(post)
        return {'resultCode': 0,
                'messages': 'Данные успешно добавлены в БД',
                'data': []}
    except Exception as e:
        return {'resultCode': 1,
                'messages': ["Отправлены не верные данные.", e],
                'data': []}


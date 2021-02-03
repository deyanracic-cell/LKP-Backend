import ast
import time

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
from starlette.middleware.sessions import SessionMiddleware

from core.admin import routers as admin_router
from core.auth import routers as auth_router
from core.auth.models import Post, User
from core.comm.routers import router as comm_router
from core.mobile import routers as mobile_router
from core.srv.config import ALLOWED_HOSTS, PROJECT_NAME
from core.srv.db.mongodb import engine
from core.srv.git.git import router as git_router
from core.srv.security.dependencies import (verify_token_cookie,
                                            verify_token_header)

logger.add('/var/www/lkp_fa/logs/log.csv',
           format="{time}, {level}, {extra[user]}, {extra[method]}, {extra[path]}, {message}, {extra[code]}",
           rotation="00:00",
           compression="zip",
           enqueue=True)

my_logger = logger.bind(user='', method='', path='', code='')

my_logger.info("Server started")


def create_app() -> FastAPI:
    app = FastAPI(title=PROJECT_NAME, debug=False)

    return app


app = create_app()


@app.middleware("http")
async def add_logs(request: Request, call_next):
    start_time = time.time()
    raw_token = request.headers.get('Authorization')
    try:
        response = await call_next(request)
    except Exception as e:
        my_logger.bind(method=request.method,
                       path=request.url.path,
                       code=response.status_code).info(e)
        return response
    if raw_token:
        token = raw_token.split(' ')[1]
        user = await engine.find_one(User, User.access_token == token)
        if user:
            my_logger.bind(user=user.login,
                           method=request.method,
                           path=request.url.path,
                           code=response.status_code).info('message')
    else:
        my_logger.bind(method=request.method,
                   path=request.url.path,
                   code=response.status_code).info('message')
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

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


@app.get("/test")
async def get_test(request: Request):
    """
    Тестовые методы, потом их убрать отсюда
    """
    posts = await engine.find(Post)
    return {'resultCode': 0,
            'messages': '',
            'data': posts}


@app.post("/test")
async def post_test(request: Request):
    """
    Тестовые методы, потом их убрать отсюда
    """
    body = await request.body()
    body = body.decode('utf-8')
    print(body)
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


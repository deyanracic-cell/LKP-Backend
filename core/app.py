"""
Модуль, отвечающий за приложение. Здесь собирается приложение из множества компонентов
"""
import ast
import time

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
from starlette.middleware.sessions import SessionMiddleware
from core.auth import routers as auth_router
from core.auth.models import Post, User
from core.comm.routers import router as comm_router
from core.banners.routers import router as banner_router
from core.promo.routs import router as promo_router
from core.srv.config import ALLOWED_HOSTS, PROJECT_NAME
from core.srv.db.mongo_utils import engine, transfer
from core.srv.git.git import router as git_router
from core.srv.security.dependencies import (verify_token_header)
from fastapi_utils.tasks import repeat_every
from core.srv.config import ROOT_DIR
from fastapi.staticfiles import StaticFiles
from core.admin import include_admin_routes

"""
Инициализация логера с некоторыми настройками.
"""
logger.add(str(ROOT_DIR) + '/logs/log.csv',
           format="{time}, {level}, {extra[user]}, {extra[method]}, {extra[path]}, {message}, {extra[code]}",
           rotation="00:00",
           compression="zip",
           enqueue=True)
my_logger = logger.bind(user='', method='', path='', code='')
my_logger.info("Server started")


app = FastAPI(title=PROJECT_NAME, debug=False)

app.mount("/static", StaticFiles(directory=f'{str(ROOT_DIR)}/static'), name="static")


@app.on_event("startup")
@repeat_every(seconds=60 * 60, wait_first=True)
async def data_transfer() -> None:
    """
    Регламентное задание для трансфера данных из 1С
    """
    await transfer()


# TODO проверить будет ли работать если хоть один запрос вернет 500
@app.middleware("http")
async def add_logs(request: Request, call_next):
    """
    Мидл для написания логов по каждому реквесту
    """
    start_time = time.time()
    raw_token = request.headers.get('Authorization')
    response = await call_next(request)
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

"""
Подключаем роуты из разных частей к приложению, навешиваем на них проверки, префиксы.
"""
app.include_router(auth_router.router, prefix='/auth', tags=['auth'])
# app.include_router(admin_router.router, prefix='/admin', tags=["admin"])
app.include_router(git_router, prefix='/git', tags=["git"])
app.include_router(comm_router, prefix='/comm', tags=["comm"], dependencies=[Depends(verify_token_header)])
app.include_router(banner_router, prefix='/api/banners', tags=['banners'])
app.include_router(promo_router, prefix='/api/promo', tags=['promo'], dependencies=[Depends(verify_token_header)])

include_admin_routes(app)


@app.get("/test")
async def get_test():
    """
    Тестовые методы, потом их убрать отсюда
    """
    posts = await engine.find(Post)
    return {'resultCode': 0,
            'messages': '',
            'data': posts}


@app.post("/test")
async def post_test(request: Request, post: Post):
    """
    Тестовые методы, потом их убрать отсюда
    """
    body = await request.body()
    body = body.decode('utf-8')
    print(body)
    try:
        content = ast.literal_eval(body)
        # post = Post(test=content['Test'], comment=content['Comment'], test_camel_case=content['testCamelCase'])
        # print(post)
        await engine.save(post)
        return {'resultCode': 0,
                'messages': 'Данные успешно добавлены в БД',
                'data': []}
    except Exception as e:
        return {'resultCode': 1,
                'messages': ["Отправлены неверные данные.", e],
                'data': []}

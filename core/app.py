"""
Модуль, отвечающий за приложение. Здесь собирается приложение из множества компонентов
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from core import exception_handlers, middlewares, patches
from core.admin_panel.routes import admin_panel_router
from core.api.apps.routes import api_router as apps_router
from core.events import shutdown_event, startup_event
from core.srv.app_log import AppLog
from core.srv.config import DOCS_DIR, DOCS_URL, MEDIA_DIR, MEDIA_URL, PROJECT_NAME, STATIC_DIR, STATIC_URL
from core.srv.di.utils import DIUtils
from core.srv.func.func import authorized_path_append
from core.srv.login_redirect import LoginRedirect

patches.patch_fast_api_setup()

# базовые настройки приложения FastAPI
BASE_FAST_API_SETTINGS = dict(title=PROJECT_NAME, debug=False, redoc_url=None)

API_DESCRIPTION = """
ЛКП REST API документация.
"""

# инициализация приложения FastApi
app = FastAPI(**BASE_FAST_API_SETTINGS, version="1.0", description=API_DESCRIPTION)

# ПОДКЛЮЧЕНИЕ EVENTS
# используется для определения, что сервер полностью запущен/остановлен
# используется в скриптах run_server.sh, run_tests.sh, shutdown_server.sh и др.,
# которые в свою очередь используется в GitLab CI/CD
app.add_event_handler("startup", startup_event)
app.add_event_handler("shutdown", shutdown_event)

app.mount(STATIC_URL, StaticFiles(directory=STATIC_DIR), name="static")
app.mount(MEDIA_URL, StaticFiles(directory=MEDIA_DIR), name="media")
app.mount(DOCS_URL, StaticFiles(directory=DOCS_DIR), name="docs")

# # подключение middlewares
middlewares.add_all_middlewares(app)

# подключение exception handlers
exception_handlers.add_all_exception_handlers(app)

# инициализация контейнеров для DI
# если контейнеры не создать, то не произойдет wiring
app.containers = DIUtils.initialize_containers()

# логирование запросов и ответов
AppLog(app)

# проверка прав и редирект (админка)
LoginRedirect(app)

# подключение роутов админ панели
app.include_router(admin_panel_router)

app.include_router(apps_router)
authorized_path_append(app)

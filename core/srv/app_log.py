import json
import os
import re
import time
import traceback
from typing import Any, Dict

from dependency_injector.wiring import Provide
from fastapi import FastAPI, Request
from loguru import logger
from starlette.responses import JSONResponse, Response, StreamingResponse

from core.loggers import app_logger
from core.srv.config import LOG_LEVEL, LOG_OVERTIME_DURATION, LOG_USER, LOGS_DIR, MONGODB_IP
from core.srv.func.func import get_client_ip
from core.srv.services.users.containers import UsersAppContainer
from core.srv.services.users.services.user import UserService


class AppLog:
    _my_logger = None
    _detailed_methods = []

    _sensitive_fields = {
        "password",
        "passwd",
        "token",
        "authorization",
        "auth",
        "secret",
        "key",
        "credential",
        "pin",
        "otp",
        "session",
        "cookie",
    }

    _user_service: UserService = Provide[UsersAppContainer.user_service]

    def __init__(self, app: FastAPI):
        """
        Инициализация логера с некоторыми настройками.
        """
        # базовый логгер
        logger.add(
            os.path.join(LOGS_DIR, "log.csv"),
            format="{time},{level},{extra[client]},{extra[user]},{extra[method]},{extra[path]},"
            '"{message}",{extra[code]},{extra[duration]},{extra[headers]},,{extra[body]}',
            filter=lambda record: "client" in record["extra"],
            retention="2 days",
            enqueue=True,
        )

        # логгер для запросов, которые обрабатывались дольше заданного времени
        logger.add(
            os.path.join(LOGS_DIR, "log_overtime.csv"),
            format="{time},{level},{extra[client]},{extra[user]},{extra[method]},{extra[path]},"
            '"{message}",{extra[code]},{extra[duration]}',
            rotation="500 MB",
            filter=lambda record: "client" in record["extra"]
            and record.get("extra", {}).get("duration", 0) > LOG_OVERTIME_DURATION,
            enqueue=True,
        )

        self._my_logger = logger.bind(
            client="",
            user="",
            method="",
            path="",
            code="",
            duration=0,
            headers="",
            body="",
            query_params="",
            request_body="",
            exception_trace="",
            user_agent="",
        )
        self._my_logger.info(f"Using MongoDB: {MONGODB_IP}")
        self.init_middleware(app)

        self._detailed_methods.append("/push")

    def _mask_sensitive_data(self, data: Any) -> Any:
        """Маскировать чувствительные данные в логах"""
        if isinstance(data, dict):
            masked_data = {}
            for key, value in data.items():
                key_lower = str(key).lower()
                if any(sensitive in key_lower for sensitive in self._sensitive_fields):
                    masked_data[key] = "***MASKED***"
                else:
                    masked_data[key] = self._mask_sensitive_data(value)
            return masked_data
        elif isinstance(data, list):
            return [self._mask_sensitive_data(item) for item in data]
        elif isinstance(data, str) and len(data) > 100:
            # Обрезаем очень длинные строки
            return data[:100] + "..."
        return data

    def _get_request_info(self, request: Request) -> Dict[str, Any]:
        """Извлечь полную информацию о запросе для логирования"""
        try:
            return {
                "method": request.method,
                "url": str(request.url),
                "path": request.url.path,
                "query_params": dict(request.query_params),
                "user_agent": request.headers.get("user-agent", ""),
                "content_type": request.headers.get("content-type", ""),
                "remote_addr": get_client_ip(request),
            }
        except (AttributeError, ValueError) as e:
            return {"error": f"Failed to extract request info: {str(e)}"}

    def get_log_message(self, request: Request, response: any, path: str, message: str) -> str:
        res = [x for x in self._detailed_methods if re.search(x, path)]
        if len(res) > 0:
            # d = await self._response_detail_starlett(response.__dict__['body_iterator'])
            return f"{message}. Request: {str(request)}. Response: {str(response)}"

        return message

    def init_middleware(self, app: FastAPI):
        app.middleware("http")(self.response_with_log)

    async def response_with_log(self, request: Request, call_next):
        start_time = time.time()

        # Извлекаем информацию о запросе для улучшенного логирования
        request_info = self._get_request_info(request)

        # Получаем тело запроса для логирования (с обработкой ошибок)
        request_body = ""
        try:
            body_bytes = await request.body()
            if body_bytes:
                request_body = body_bytes.decode("utf-8")[:1000]  # Ограничиваем длину строки до 1000 символов
                # Пытаемся разобрать как JSON для лучшего форматирования
                try:
                    request_body_json = json.loads(request_body)
                    request_body = json.dumps(self._mask_sensitive_data(request_body_json))
                except (json.JSONDecodeError, UnicodeDecodeError):
                    pass
        except (UnicodeDecodeError, ValueError) as e:
            request_body = f"Error reading request body: {str(e)}"

        is_error = False
        message_error = ""
        exception_trace = ""

        try:
            response = await call_next(request)
        except Exception as e:
            is_error = True
            message_error = str(e)
            exception_trace = traceback.format_exc()
            app_logger.logger.opt(exception=True).error(
                f"Unhandled exception in request processing: {message_error}\n"
                f"Request: {request_info}\n"
                f"Request body: {request_body}\n"
                f"Traceback: {exception_trace}"
            )
            response = JSONResponse({"detail": message_error}, status_code=500)

        if LOG_LEVEL == 3 or (LOG_LEVEL == 2 and response.status_code >= 400) or (LOG_LEVEL == 1 and is_error):
            user = None
            path = request.url.path
            if LOG_USER and "api" in path and all(s not in path for s in ("login", "registration")):
                app_logger.logger.info(f"GOT HEADERS: {request.headers}")

                cookie = request.headers.get("cookie")
                if cookie:
                    user = request.cookies.get("userlogin")
                else:
                    try:
                        _user = await self._user_service.get_user_by_request(request)
                        user = _user.phone
                    except (ValueError, AttributeError):
                        app_logger.logger.opt(exception=True).error("Failed to get user info")
                    except Exception:
                        app_logger.logger.opt(exception=True).error("Failed to get user info (common exception)")

            client = get_client_ip(request)

            log_bind = self._my_logger.bind(
                client=client,
                user=user,
                method=request.method,
                path=path,
                code=response.status_code,
                duration=round(time.time() - start_time, 3),
                headers=str(request.headers.__dict__),
                query_params=json.dumps(self._mask_sensitive_data(dict(request.query_params))),
                request_body=request_body,
                exception_trace=exception_trace,
                user_agent=request_info.get("user_agent", ""),
                body="",
            )

            if response.status_code < 400:
                log_bind.info(self.get_log_message(request, response, path, "OK"))
            else:
                if is_error:
                    detail = f"Exception: {message_error}"
                    # Улучшенное логирование ошибок с полным контекстом
                    enhanced_message = (
                        f"ERROR: {detail}\n"
                        f"Request Info: {json.dumps(request_info, ensure_ascii=False)}\n"
                        f"Request Body: {request_body}\n"
                        f"User: {user}\n"
                        f"Duration: {round(time.time() - start_time, 3)}s"
                    )
                    if exception_trace:
                        enhanced_message += f"\nStack Trace: {exception_trace}"

                    log_bind.error(enhanced_message)
                elif isinstance(response, StreamingResponse):
                    body = await self._response_body(response)
                    detail = await self._response_detail_starlett(body)

                    response = Response(
                        content=body,
                        status_code=response.status_code,
                        headers=dict(response.headers),
                        media_type=response.media_type,
                    )

                    enhanced_message = (
                        f"ERROR: {detail}\n"
                        f"Request Info: {json.dumps(request_info, ensure_ascii=False)}\n"
                        f"Request Body: {request_body}\n"
                        f"Response Status: {response.status_code}"
                    )
                    log_bind.error(enhanced_message)
                else:
                    detail = await self._response_detail_HTTP(response)
                    enhanced_message = (
                        f"ERROR: {detail}\n"
                        f"Request Info: {json.dumps(request_info, ensure_ascii=False)}\n"
                        f"Request Body: {request_body}\n"
                        f"Response Status: {response.status_code}"
                    )
                    log_bind.error(enhanced_message)

        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        return response

    async def _response_body(self, response):
        body = b""
        async for chunk in response.body_iterator:
            body += chunk
        return body

    async def _response_detail_starlett(self, body) -> str:
        try:
            js_body = json.loads(body.decode())
            return js_body["detail"] if js_body.__contains__("detail") else str(js_body)
        except (json.JSONDecodeError, UnicodeDecodeError, AttributeError):
            return str(body)

    async def _response_detail_HTTP(self, response) -> str:
        try:
            return response.detail if response.__dict__.__contains__("detail") else ""
        except (AttributeError, TypeError):
            return ""

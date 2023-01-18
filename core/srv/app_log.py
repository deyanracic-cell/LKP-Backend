import json
import os
import re
import time

from dependency_injector.wiring import Provide
from fastapi import FastAPI, Request
from loguru import logger
from starlette.responses import JSONResponse, Response, StreamingResponse

from core.loggers import app_logger
from core.srv.config import LOG_LEVEL, LOG_USER, MONGODB_IP, LOG_OVERTIME_DURATION, LOGS_DIR
from core.srv.services.users.containers import UsersAppContainer
from core.srv.services.users.services.user import UserService
from core.srv.func.func import get_client_ip


class AppLog:
    _my_logger = None
    _detailed_methods = []

    _user_service: UserService = Provide[UsersAppContainer.user_service]

    def __init__(self, app: FastAPI):
        """
        Инициализация логера с некоторыми настройками.
        """
        # базовый логгер
        logger.add(os.path.join(LOGS_DIR, 'log.csv'),
                   format='{time},{level},{extra[client]},{extra[user]},{extra[method]},{extra[path]},'
                          '"{message}",{extra[code]},{extra[duration]},{extra[headers]},,{extra[body]}',
                   filter=lambda record: "client" in record["extra"],
                   retention="2 days",
                   enqueue=True)

        # логгер для запросов, которые обрабатывались дольше заданного времени
        logger.add(os.path.join(LOGS_DIR, 'log_overtime.csv'),
                   format='{time},{level},{extra[client]},{extra[user]},{extra[method]},{extra[path]},'
                          '"{message}",{extra[code]},{extra[duration]}',
                   rotation="500 MB",
                   filter=lambda record: "client" in record["extra"] and
                                         record.get('extra', {}).get('duration', 0) > LOG_OVERTIME_DURATION,
                   enqueue=True)

        self._my_logger = logger.bind(client='', user='', method='', path='', code='', duration=0, headers='', body='')
        self._my_logger.info(f'Using MongoDB: {MONGODB_IP}')
        self.init_middleware(app)

        self._detailed_methods.append('/push')

    def get_log_message(self, request: Request, response: any, path: str, message: str) -> str:
        res = [x for x in self._detailed_methods if re.search(x, path)]
        if len(res) > 0:
            # d = await self._response_detail_starlett(response.__dict__['body_iterator'])
            return f'{message}. Request: {str(request)}. Response: {str(response)}'

        return message

    def init_middleware(self, app: FastAPI):
        app.middleware("http")(self.response_with_log)

    async def response_with_log(self, request: Request, call_next):
        start_time = time.time()

        # body_str = await request.body()

        is_error = False
        message_error = ''

        try:
            response = await call_next(request)
        except Exception as e:
            is_error = True
            message_error = str(e)
            app_logger.logger.opt(exception=True).error(message_error)
            response = JSONResponse({'detail': message_error}, status_code=500)

        if LOG_LEVEL == 3 \
                or (LOG_LEVEL == 2 and response.status_code >= 400) \
                or (LOG_LEVEL == 1 and is_error):
            user = None
            path = request.url.path
            if LOG_USER:
                cookie = request.headers.get('cookie')
                if cookie:
                    user = request.cookies.get('userlogin')
                # else:
                    # try:
                    #     # _user = await self._user_service.get_user_by_request(request)
                    #     # user = _user.phone
                    # except Exception:
                    #     pass

            client = get_client_ip(request)
            # body_str = await request.body()
            # print('ddddddddddddddddd', body_str)
            log_bind = self._my_logger.bind(client=client,
                                            user=user,
                                            method=request.method,
                                            path=path,
                                            code=response.status_code,
                                            duration=time.time() - start_time,
                                            headers=str(request.headers.__dict__))

            if response.status_code < 400:
                log_bind.info(self.get_log_message(request, response, path, "OK"))
            else:
                if is_error:
                    detail = message_error
                elif type(response) == StreamingResponse:
                    body = await self._response_body(response)
                    detail = await self._response_detail_starlett(body)

                    response = Response(
                        content=body,
                        status_code=response.status_code,
                        headers=dict(response.headers),
                        media_type=response.media_type,
                    )
                else:
                    detail = await self._response_detail_HTTP(response)

                log_bind.error(self.get_log_message(request, response, path, detail))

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
            return js_body['detail'] if js_body.__contains__('detail') else str(js_body)
        except:
            return str(body)

    async def _response_detail_HTTP(self, response) -> str or None:
        try:
            return response.detail if response.__dict__.__contains__('detail') else None
        except:
            return None

import abc
import asyncio
import json as JSON
import os
import time
from dataclasses import dataclass, field
from socket import AF_INET
from typing import Any, Dict, Optional, Union

from aiohttp import ClientSession, ClientTimeout, TCPConnector
from loguru import logger

from core.srv.config import COUNT_HTTP_REQUEST_RETRIES, LOGS_DIR, VERIFY_SSL
from core.srv.settings import settings

http_client_logger = logger.add(
    os.path.join(LOGS_DIR, "http_client.tsv"),
    format="{time}\t{level}\t{extra[method]}\t{extra[status]}\t{extra[host]}\t"
    "{extra[path]}\t{extra[duration]}\t{extra[headers]}\t"
    "{extra[request_data]}\t{extra[response_data]}",
    rotation="200 MB",
    filter=__name__,
    enqueue=True,
)


def _truncate_data(data: Any, max_length: int = 1000) -> Any:
    """Ограничить размер данных для логирования (учитывает DEBUG флаг)"""
    if data is None:
        return data

    # Если DEBUG включен, возвращаем данные без ограничений
    if settings.DEBUG:
        return data

    data_str = str(data)
    if len(data_str) <= max_length:
        return data

    if isinstance(data, (dict, list)):
        try:
            json_str = JSON.dumps(data, ensure_ascii=False)
            if len(json_str) <= max_length:
                return data
            return f"{json_str[:max_length]}...[TRUNCATED:{len(json_str)-max_length} chars]"
        except (TypeError, ValueError):
            pass

    return f"{data_str[:max_length]}...[TRUNCATED:{len(data_str)-max_length} chars]"


def _mask_sensitive_data(data: Any) -> Any:
    """Замаскировать чувствительные данные (учитывает MASK_SENSITIVE_DATA флаг)"""
    # Если маскировка отключена, возвращаем данные как есть
    if not settings.MASK_SENSITIVE_DATA:
        return data

    if not isinstance(data, (dict, list)):
        return data

    sensitive_keys = {
        "passport",
        "passportSeries",
        "passportNumber",
        "passportIssueDate",
        "inn",
        "phone",
        "address",
        "birthdate",
        "fileData",
        "password",
        "token",
        "auth",
        "credential",
        "secret",
        "key",
    }

    if isinstance(data, dict):
        masked = {}
        for key, value in data.items():
            key_lower = str(key).lower()
            if any(sens in key_lower for sens in sensitive_keys):
                masked[key] = "***MASKED***"
            elif isinstance(value, (dict, list)):
                masked[key] = _mask_sensitive_data(value)
            else:
                masked[key] = value
        return masked

    elif isinstance(data, list):
        # В DEBUG режиме или когда маскировка отключена - не ограничиваем размер массивов
        if settings.DEBUG or not settings.MASK_SENSITIVE_DATA:
            return [_mask_sensitive_data(item) for item in data]
        elif len(data) > 5:  # Если массив большой, показываем только первые 5 элементов
            return [_mask_sensitive_data(item) for item in data[:5]] + [f"...[+{len(data)-5} more items]"]
        return [_mask_sensitive_data(item) for item in data]

    return data


class AbstractAsyncHTTP(abc.ABC):
    @abc.abstractmethod
    async def get(self, url: str = None, headers: dict = None, params: Dict = None) -> Dict[str, any]:
        pass

    @abc.abstractmethod
    async def post(
        self,
        url: str = None,
        headers: dict = None,
        params: Dict = None,
        data: str = None,
        json: Union[Dict, list] = None,
    ) -> Dict[str, any]:
        pass

    @abc.abstractmethod
    async def put(
        self,
        url: str = None,
        headers: dict = None,
        params: Dict = None,
        data: str = None,
        json: Union[Dict, list] = None,
    ) -> Dict[str, any]:
        pass

    @abc.abstractmethod
    async def delete(self, url: str = None, headers: dict = None, params: Dict = None) -> Dict[str, any]:
        pass

    @abc.abstractmethod
    async def patch(
        self,
        url: str = None,
        headers: dict = None,
        params: Dict = None,
        data: str = None,
        json: Union[Dict, list] = None,
    ) -> Dict[str, any]:
        pass


@dataclass
class AsyncBaseApi(AbstractAsyncHTTP):
    headers: dict = field(default_factory=dict)
    aiohttp_client: Optional[ClientSession] = field(default=None)

    def __post_init__(self):
        if isinstance(self.headers, dict):
            self.headers = {**self._get_default_headers(), **self.headers}
        else:
            self.headers = self._get_default_headers()

    def add_custom_header(self, key: str = None, value: str = None):
        self.headers.update({key: value})

    def clear_custom_headers(self):
        self.headers = self._get_default_headers()

    def _get_default_headers(self) -> Dict[str, any]:
        return {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "LKP",
        }

    @classmethod
    def get_aiohttp_client(cls) -> ClientSession:
        if cls.aiohttp_client is None:
            timeout = ClientTimeout(total=240)
            connector = TCPConnector(family=AF_INET, limit_per_host=100)
            cls.aiohttp_client = ClientSession(timeout=timeout, connector=connector)

        return cls.aiohttp_client

    @classmethod
    async def close_aiohttp_client(cls) -> None:
        if cls.aiohttp_client:
            await cls.aiohttp_client.close()
            cls.aiohttp_client = None

    async def get(self, url: str = None, headers: dict = None, params: Dict = None) -> Dict[str, any]:
        # Объединяем заголовки экземпляра с переданными
        merged_headers = {**self.headers, **(headers or {})}
        return await self._execute_request(
            method="GET",
            url=url,
            params=params,
            headers=merged_headers,
        )

    async def post(
        self,
        url: str = None,
        headers: dict = None,
        params: Dict = None,
        data: str = None,
        json: Union[Dict, list] = None,
    ) -> Dict[str, any]:
        # Объединяем заголовки экземпляра с переданными
        merged_headers = {**self.headers, **(headers or {})}
        return await self._execute_request(
            method="POST", url=url, params=params, body=data, headers=merged_headers, json=json
        )

    async def put(
        self,
        url: str = None,
        headers: dict = None,
        params: Dict = None,
        data: str = None,
        json: Union[Dict, list] = None,
    ) -> Dict[str, any]:
        # Объединяем заголовки экземпляра с переданными
        merged_headers = {**self.headers, **(headers or {})}
        return await self._execute_request(
            method="PUT", url=url, params=params, body=data, headers=merged_headers, json=json
        )

    async def delete(self, url: str = None, headers: dict = None, params: Dict = None) -> Dict[str, any]:
        # Объединяем заголовки экземпляра с переданными
        merged_headers = {**self.headers, **(headers or {})}
        return await self._execute_request(
            method="DELETE",
            url=url,
            params=params,
            headers=merged_headers,
        )

    async def patch(
        self,
        url: str = None,
        headers: dict = None,
        params: Dict = None,
        data: str = None,
        json: Union[Dict, list] = None,
    ) -> Dict[str, any]:
        # Объединяем заголовки экземпляра с переданными
        merged_headers = {**self.headers, **(headers or {})}
        return await self._execute_request(
            method="PATCH", url=url, params=params, body=data, headers=merged_headers, json=json
        )

    @classmethod
    async def _execute_request(
        cls,
        method: str = None,
        url: str = None,
        headers: Dict = None,
        params: Dict = None,
        body: str = None,
        json: any = None,
        count: int = 0,
    ) -> Dict[str, any]:
        client = cls.get_aiohttp_client()
        response = {"status_code": None, "body": None, "error": None}

        request_data = None

        if json:
            request_data = json
        elif body:
            request_data = body

        begin = time.time()
        try:
            kwargs = {}
            kwargs["verify_ssl"] = VERIFY_SSL
            async with client.request(
                method=method, url=url, headers=headers, params=params, data=body, json=json, **kwargs
            ) as http_response:
                duration = round(time.time() - begin, 3)

                if "json" in http_response.content_type:
                    body = await http_response.json()
                    if isinstance(body, dict) and "error" in body:
                        if body["error"] == "false":
                            body["error"] = False
                elif "octet-stream" in http_response.content_type:
                    body_ = await http_response.read()
                    try:
                        body = JSON.loads(body_.decode()) if body_ else {}
                    except UnicodeDecodeError:
                        body = await http_response.read()
                    except Exception:
                        body = {"error": True, "messages": [body_.decode()]}
                else:
                    body = await http_response.text()

                response["body"] = body
                response["status_code"] = http_response.status

                import logging as ll

                l_logging = ll.getLogger(__name__)
                l_logging.info(f"http_response: {http_response}")
                l_logging.info(f"body: {body}")

                # Подготавливаем данные для безопасного логирования
                safe_request_data = _truncate_data(_mask_sensitive_data(request_data))
                safe_response_data = _truncate_data(_mask_sensitive_data(body))
                safe_headers = _truncate_data(dict(headers) if headers else {}, 200)

                # Логируем запрос и ответ
                with logger.contextualize(
                    method=method,
                    status=http_response.status,
                    host=http_response.url.host,
                    path=http_response.url.path,
                    duration=duration,
                    headers=safe_headers,
                    request_data=safe_request_data,
                    response_data=safe_response_data,
                ):
                    params_info = f" params={_truncate_data(params, 100)}" if params else ""
                    logger.info(
                        f"HTTP {method} {http_response.url.host}{http_response.url.path}{params_info} -> "
                        f"{http_response.status} ({duration}s)"
                    )

                    # В DEBUG режиме всегда логируем детали запроса и ответа
                    if settings.DEBUG:
                        if safe_request_data:
                            logger.info(f"Request data: {safe_request_data}")
                        if safe_response_data:
                            logger.info(f"Response data: {safe_response_data}")
                    else:
                        # В обычном режиме логируем детали только на уровне DEBUG
                        if safe_request_data:
                            logger.debug(f"Request data: {safe_request_data}")
                        if safe_response_data and http_response.status >= 400:  # Ответы только при ошибках
                            logger.debug(f"Response data: {safe_response_data}")

                http_response.raise_for_status()
        except asyncio.TimeoutError:
            if count < COUNT_HTTP_REQUEST_RETRIES:
                return await cls._execute_request(
                    method=method, url=url, params=params, body=body, headers=headers, json=json, count=count + 1
                )
        except Exception as error:
            if count < COUNT_HTTP_REQUEST_RETRIES and str(error).lower().find("cannot connect to host") > -1:
                return await cls._execute_request(
                    method=method, url=url, params=params, body=body, headers=headers, json=json, count=count + 1
                )
            response["error"] = error
        return response

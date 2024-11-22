import abc
import asyncio
import os
import time
import json as JSON
from socket import AF_INET
from typing import Dict, Optional, Union

from aiohttp import ClientSession, ClientTimeout, TCPConnector
from dataclasses import dataclass, field
from loguru import logger

from core.srv.config import COUNT_HTTP_REQUEST_RETRIES, LOGS_DIR
from core.srv.settings import is_production

http_client_logger = logger.add(os.path.join(LOGS_DIR, 'http_client.tsv'),
                                format='{time}\t{level}\t{extra[method]}\t{extra[status]}\t{extra[host]}\t'
                                       '{extra[path]}\t{extra[duration]}\t{extra[headers]}\t'
                                       '{extra[request_data]}\t{extra[response_data]}',
                                rotation="200 MB",
                                filter=__name__,
                                enqueue=True
                                )


class AbstractAsyncHTTP(abc.ABC):
    @abc.abstractmethod
    async def get(self, url: str = None, headers: dict = None, params: Dict = None) -> Dict[str, any]:
        pass

    @abc.abstractmethod
    async def post(
            self, url: str = None, headers: dict = None, params: Dict = None, data: str = None,
            json: Union[Dict, list] = None
    ) -> Dict[str, any]:
        pass

    @abc.abstractmethod
    async def put(
            self, url: str = None, headers: dict = None, params: Dict = None, data: str = None,
            json: Union[Dict, list] = None
    ) -> Dict[str, any]:
        pass

    @abc.abstractmethod
    async def delete(self, url: str = None, headers: dict = None, params: Dict = None) -> Dict[str, any]:
        pass

    @abc.abstractmethod
    async def patch(
            self, url: str = None, headers: dict = None, params: Dict = None, data: str = None,
            json: Union[Dict, list] = None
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
        return await self._execute_request(
            method="GET",
            url=url,
            params=params,
            headers=headers,
        )

    async def post(
            self, url: str = None, headers: dict = None, params: Dict = None, data: str = None,
            json: Union[Dict, list] = None
    ) -> Dict[str, any]:
        return await self._execute_request(
            method="POST",
            url=url,
            params=params,
            body=data,
            headers=headers,
            json=json
        )

    async def put(
            self, url: str = None, headers: dict = None, params: Dict = None, data: str = None,
            json: Union[Dict, list] = None
    ) -> Dict[str, any]:
        return await self._execute_request(
            method="PUT",
            url=url,
            params=params,
            body=data,
            headers=headers,
            json=json
        )

    async def delete(self, url: str = None, headers: dict = None, params: Dict = None) -> Dict[str, any]:
        return await self._execute_request(
            method="DELETE",
            url=url,
            params=params,
            headers=headers,
        )

    async def patch(
            self, url: str = None, headers: dict = None, params: Dict = None, data: str = None,
            json: Union[Dict, list] = None
    ) -> Dict[str, any]:
        return await self._execute_request(
            method="PATCH",
            url=url,
            params=params,
            body=data,
            headers=headers,
            json=json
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
            count: int = 0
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
            if not is_production():
                kwargs['verify_ssl'] = False
            async with client.request(
                    method=method, url=url, headers=headers, params=params, data=body, json=json, **kwargs
            ) as http_response:
                duration = round(time.time() - begin, 3)

                if "json" in http_response.content_type:
                    body = await http_response.json()
                    if isinstance(body, dict) and 'error' in body:
                        if body['error'] == "false":
                            body['error'] = False
                elif "octet-stream" in http_response.content_type:
                    body_ = await http_response.read()
                    try:
                        body = JSON.loads(body_.decode()) if body_ else {}
                    except UnicodeDecodeError:
                        body = await http_response.read()
                    except:
                        body = {
                            'error': True,
                            'messages': [body_.decode()]
                        }
                else:
                    body = await http_response.text()

                response["body"] = body
                response["status_code"] = http_response.status

                with logger.contextualize(method=method, status=http_response.status, host=http_response.url.host,
                                          path=http_response.url.path, duration=duration, headers=headers,
                                          request_data=request_data, response_data=body):
                    logger.info(None)

                http_response.raise_for_status()
        except asyncio.TimeoutError:
            if count < COUNT_HTTP_REQUEST_RETRIES:
                return await cls._execute_request(method=method,
                                                  url=url,
                                                  params=params,
                                                  body=body,
                                                  headers=headers,
                                                  json=json,
                                                  count=count + 1)
        except Exception as error:
            if count < COUNT_HTTP_REQUEST_RETRIES and str(error).lower().find('cannot connect to host') > -1:
                return await cls._execute_request(method=method,
                                                  url=url,
                                                  params=params,
                                                  body=body,
                                                  headers=headers,
                                                  json=json,
                                                  count=count + 1)
            response["error"] = error
        return response

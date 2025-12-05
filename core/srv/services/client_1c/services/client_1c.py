import abc
from enum import Enum
from typing import Dict, Union

from fastapi import status
from loguru import logger
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse

from core.srv.func.http_client import AbstractAsyncHTTP
from core.srv.func.url import url_concat
from core.srv.messages_log import AbstractLogger


class MethodResult(int, Enum):
    JSONResponse = 0
    Data = 1


class AbstractClient1c(abc.ABC):
    __api_client: AbstractAsyncHTTP
    __logger: AbstractLogger
    __headers: {}

    @abc.abstractmethod
    async def get(self, url: str, method_result: MethodResult, params: dict = None):
        """Метод для выполнения get-запроса к сервисам 1С"""

    @abc.abstractmethod
    async def post(self, url: str, data: Union[Dict, list, str] = None, params: dict = None):
        """Метод для выполнения post-запроса к сервисам 1С"""

    @abc.abstractmethod
    async def put(self, url: str, data: Union[Dict, list, str] = None, params: dict = None):
        """Метод для выполнения put-запроса к сервисам 1С"""

    @abc.abstractmethod
    async def delete(self, url: str, params: dict = None):
        """Метод для выполнения delete-запроса к сервисам 1С"""

    @abc.abstractmethod
    async def patch(self, url: str, data: Union[Dict, list, str] = None, params: dict = None):
        """Метод для выполнения patch-запроса к сервисам 1С"""

    @abc.abstractmethod
    def update_user_guid(self, user_guid: str):
        """Метод для добавления заголовка с гуидом пользователя ЛКП"""


class Client1cService(AbstractClient1c):
    def __init__(self, authorization: str, api_client: AbstractAsyncHTTP, logger: AbstractLogger, base_url: str = ""):
        self.__api_client = api_client
        self.__logger = logger
        self.__headers = {"Authorization": authorization}
        self.__base_url = base_url

    @staticmethod
    def __handle_errors(code):
        match code:
            case status.HTTP_401_UNAUTHORIZED:
                raise HTTPException(status_code=400, detail="server authorisation error")
            case status.HTTP_404_NOT_FOUND:
                raise HTTPException(status_code=404, detail="not found")
            case status.HTTP_500_INTERNAL_SERVER_ERROR:
                raise HTTPException(status_code=400, detail="unexpected error")

    def _get_url(self, url: str):
        return url_concat(self.__base_url, url) if self.__base_url else url

    async def get(self, url: str, method_result=MethodResult.JSONResponse, params: dict = None):
        res = None
        try:
            url = self._get_url(url)
            res = await self.__api_client.get(url=url, headers=self.__headers, params=params)
            status_code = res.get("status_code")
            self.__handle_errors(status_code)
            content = res.get("body")

            logger.info(f"Request to 1C: {url}")
            logger.info(f"Status from 1C: {status_code}")
            logger.info(f"Response from 1C: {content}")

            if status_code is None:
                res_error = res.get("error")
                if res_error is not None and hasattr(res_error, "message"):
                    err_mess = res_error.message
                elif res_error is not None:
                    err_mess = str(res_error)
                else:
                    err_mess = ""

                self.__logger.error(message=f"Error message: {err_mess}; url: {url}", definition="request_to_1c")

                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="недоступен сервер 1с")

        except HTTPException as e:
            res_body = res.get("body")
            return JSONResponse(
                status_code=e.status_code,
                content={
                    "resultCode": 1,
                    "messages": [e.detail] if res is None else [e.detail, res_body] if res_body else [e.detail],
                    "data": [],
                },
            )
        except Exception as e:
            return JSONResponse(
                status_code=400, content={"resultCode": 1, "messages": ["недоступен сервер 1с", e.args[0]], "data": []}
            )

        if method_result == MethodResult.JSONResponse:
            return JSONResponse(
                status_code=200,
                content={"resultCode": content["error"], "messages": content["messages"], "data": content["data"]},
            )
        else:
            return content

    async def post(self, url, data=None, params: dict = None):
        _data = data if isinstance(data, str) else None
        _json = None if isinstance(data, str) else data

        try:
            url = self._get_url(url)
            res = await self.__api_client.post(url=url, headers=self.__headers, data=_data, json=_json, params=params)

            status_code = res.get("status_code")
            body = res.get("body")

            logger.info(f"Request to 1C: {url}")
            logger.info(f"Status from 1C: {status_code}")
            logger.info(f"Response from 1C: {body}")

            self.__handle_errors(res.get("status_code"))
            if isinstance(body, Dict) and body.get("error"):
                raise HTTPException(
                    status_code=400, detail=(body.get("error") and body.get("messages")[0]) or str(res.get("error"))
                )
            return body
        except HTTPException as e:
            raise HTTPException(status_code=e.status_code, detail=e.detail)
        except Exception:
            raise HTTPException(status_code=400, detail="недоступен сервер 1с")

    async def put(self, url, data=None, params: dict = None):
        _data = data if isinstance(data, str) else None
        _json = None if isinstance(data, str) else data

        try:
            res = await self.__api_client.put(
                url=self._get_url(url), headers=self.__headers, data=_data, json=_json, params=params
            )
            self.__handle_errors(res.get("status_code"))
            body = res.get("body")
            if body.get("error"):
                raise HTTPException(
                    status_code=400, detail=(body.get("error") and body.get("messages")[0]) or str(res.get("error"))
                )
            return body
        except HTTPException as e:
            raise HTTPException(status_code=e.status_code, detail=e.detail)
        except Exception:
            raise HTTPException(status_code=400, detail="недоступен сервер 1с")

    async def delete(self, url, params: dict = None):
        try:
            res = await self.__api_client.delete(url=self._get_url(url), headers=self.__headers, params=params)
            self.__handle_errors(res.get("status_code"))
            body = res.get("body")
            if body.get("error"):
                raise HTTPException(
                    status_code=400, detail=(body.get("error") and body.get("messages")[0]) or str(res.get("error"))
                )
            return body
        except HTTPException as e:
            raise HTTPException(status_code=e.status_code, detail=e.detail)
        except Exception:
            raise HTTPException(status_code=400, detail="недоступен сервер 1с")

    async def patch(self, url: str, data=None, params: dict = None):
        _data = data if isinstance(data, str) else None
        _json = None if isinstance(data, str) else data

        try:
            res = await self.__api_client.patch(
                url=self._get_url(url), headers=self.__headers, data=_data, json=_json, params=params
            )
            self.__handle_errors(res.get("status_code"))
            body = res.get("body")
            if isinstance(body, Dict) and body.get("error"):
                raise HTTPException(
                    status_code=400, detail=(body.get("error") and body.get("messages")[0]) or str(res.get("error"))
                )
            return body
        except HTTPException as e:
            raise HTTPException(status_code=e.status_code, detail=e.detail)
        except Exception:
            raise HTTPException(status_code=400, detail="недоступен сервер 1с")

    def update_user_guid(self, user_guid: str):
        self.__headers["X-User-GUID"] = user_guid

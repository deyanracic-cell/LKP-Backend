"""Client1C сервис использующий протокольную архитектуру."""

import json
from typing import Any, Dict, Union

from fastapi import status
from loguru import logger
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse

from core.srv.config import LKP_1C_URL
from core.srv.services.client_1c.services.client_1c import MethodResult
from core.srv.services.http_client_adapter import HttpClientAdapter
from core.srv.services.protocols import Client1cProtocol


class Client1cService(Client1cProtocol):
    """Сервис для взаимодействия с API 1C через протокольную архитектуру."""

    def __init__(self, http_client: HttpClientAdapter, authorization: str, base_url: str = LKP_1C_URL):
        """Инициализация сервиса 1C.

        Args:
            http_client: HTTP-клиент для выполнения запросов
            authorization: Basic Auth строка для авторизации
            base_url: Базовый URL для 1C API
        """
        self._http_client = http_client
        self._authorization = authorization
        self._base_url = base_url.rstrip("/")

    def _get_url(self, endpoint: str) -> str:
        """Построить полную URL для endpoint."""
        return f"{self._base_url}/{endpoint.lstrip('/')}"

    def _get_headers(self) -> Dict[str, str]:
        """Получить заголовки для запросов к 1C."""
        return {
            "Authorization": f"Basic {self._authorization}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    async def get(self, url: str, method_result=MethodResult.JSONResponse, params: Dict[str, Any] = None) -> Any:
        """Выполнить GET запрос к 1C сервису."""
        try:
            logger.debug(f"GET запрос к 1C: {url}")

            response = await self._http_client.get(
                url=self._get_url(url) if not url.startswith("http") else url,
                headers=self._get_headers(),
                params=params,
            )

            return self._process_response(response, method_result)

        except Exception as e:
            logger.error(f"Ошибка GET запроса к 1C: {str(e)}")
            return self._error_response(str(e), method_result)

    async def post(self, url: str, data: Union[Dict, list, str] = None, params: Dict[str, Any] = None) -> Any:
        """Выполнить POST запрос к 1C сервису."""
        try:
            logger.debug(f"POST запрос к 1C: {url}")

            if isinstance(data, (dict, list)):
                response = await self._http_client.post(
                    url=self._get_url(url) if not url.startswith("http") else url,
                    headers=self._get_headers(),
                    params=params,
                    json=data,
                )
            else:
                response = await self._http_client.post(
                    url=self._get_url(url) if not url.startswith("http") else url,
                    headers=self._get_headers(),
                    params=params,
                    data=data,
                )
            logger.info(f"======: {response}")
            return self._process_response(response, MethodResult.JSONResponse)

        except Exception as e:
            logger.error(f"Ошибка POST запроса к 1C: {str(e)}")
            return self._error_response(str(e), MethodResult.JSONResponse)

    async def put(self, url: str, data: Union[Dict, list, str] = None, params: Dict[str, Any] = None) -> Any:
        """Выполнить PUT запрос к 1C сервису."""
        try:
            logger.debug(f"PUT запрос к 1C: {url}")

            if isinstance(data, (dict, list)):
                response = await self._http_client.put(
                    url=self._get_url(url) if not url.startswith("http") else url,
                    headers=self._get_headers(),
                    params=params,
                    json=data,
                )
            else:
                response = await self._http_client.put(
                    url=self._get_url(url) if not url.startswith("http") else url,
                    headers=self._get_headers(),
                    params=params,
                    data=data,
                )

            return self._process_response(response, MethodResult.JSONResponse)

        except Exception as e:
            logger.error(f"Ошибка PUT запроса к 1C: {str(e)}")
            return self._error_response(str(e), MethodResult.JSONResponse)

    async def delete(self, url: str, params: Dict[str, Any] = None) -> Any:
        """Выполнить DELETE запрос к 1C сервису."""
        try:
            logger.debug(f"DELETE запрос к 1C: {url}")

            response = await self._http_client.delete(
                url=self._get_url(url) if not url.startswith("http") else url,
                headers=self._get_headers(),
                params=params,
            )

            return self._process_response(response, MethodResult.JSONResponse)

        except Exception as e:
            logger.error(f"Ошибка DELETE запроса к 1C: {str(e)}")
            return self._error_response(str(e), MethodResult.JSONResponse)

    async def patch(self, url: str, data: Union[Dict, list, str] = None, params: Dict[str, Any] = None) -> Any:
        """Выполнить PATCH запрос к 1C сервису."""
        try:
            logger.debug(f"PATCH запрос к 1C: {url}")

            if isinstance(data, (dict, list)):
                response = await self._http_client.patch(
                    url=self._get_url(url) if not url.startswith("http") else url,
                    headers=self._get_headers(),
                    params=params,
                    json=data,
                )
            else:
                response = await self._http_client.patch(
                    url=self._get_url(url) if not url.startswith("http") else url,
                    headers=self._get_headers(),
                    params=params,
                    data=data,
                )

            return self._process_response(response, MethodResult.JSONResponse)

        except Exception as e:
            logger.error(f"Ошибка PATCH запроса к 1C: {str(e)}")
            return self._error_response(str(e), MethodResult.JSONResponse)

    def _process_response(self, response: Dict[str, Any], method_result: MethodResult) -> Any:
        """Обработка ответа от 1C сервиса."""
        if not isinstance(response, dict):
            return response

        status_code = response.get("status_code")
        body = response.get("body")

        # Проверка ошибок HTTP
        if status_code and status_code >= 400:
            logger.error(f"HTTP ошибка 1C: {status_code}")
            if method_result == MethodResult.JSONResponse:
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={
                        "resultCode": 1,
                        "messages": ["недоступен сервер 1с"],
                        "data": [],
                    },
                )
            else:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="недоступен сервер 1с")

        # Обработка успешного ответа
        if isinstance(body, str):
            try:
                logger.info(f"===== body: {body}")
                content = json.loads(body)
            except json.JSONDecodeError:
                content = {"error": 1, "messages": ["Неверный формат ответа"], "data": []}
        else:
            content = body or {"error": 1, "messages": ["Пустой ответ"], "data": []}

        logger.info(f"===== content: {content}")

        # Возврат в зависимости от типа результата
        if method_result == MethodResult.JSONResponse:
            return JSONResponse(
                status_code=200,
                content={
                    "resultCode": content.get("error", 0),
                    "messages": content.get("messages", []),
                    "data": content.get("data", []),
                },
            )
        else:
            return content

    def _error_response(self, error_message: str, method_result: MethodResult) -> Any:
        """Создание ответа об ошибке."""
        if method_result == MethodResult.JSONResponse:
            return JSONResponse(
                status_code=400,
                content={
                    "resultCode": 1,
                    "messages": ["недоступен сервер 1с", error_message],
                    "data": [],
                },
            )
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="недоступен сервер 1с")

    # === ОБЩИЕ МЕТОДЫ ДЛЯ УСТРАНЕНИЯ ДУБЛИРОВАНИЯ ===

    async def get_cities(self) -> Any:
        """Получить список городов из 1C (общий метод)."""
        return await self.get("core/cities", MethodResult.Data)

    async def get_user_segments(self, user_id: str) -> Any:
        """Получить сегменты пользователя из 1C."""
        return await self.get(f"core/user/segments/{user_id}", MethodResult.Data)

    async def get_user_services(self, user_uuid: str) -> Any:
        """Получить сервисы пользователя из 1C."""
        return await self.get(f"core/services/{user_uuid}", MethodResult.Data)

    async def get_user_suppliers(self, user_uuid: str) -> Any:
        """Получить поставщиков пользователя из 1C."""
        return await self.get(f"core/user/suppliers/{user_uuid}", MethodResult.Data)

    async def get_endpoint(self, endpoint: str, method_result=MethodResult.Data, params: Dict[str, Any] = None) -> Any:
        """Универсальный GET для любых 1C эндпоинтов."""
        return await self.get(endpoint, method_result, params)

    async def post_endpoint(
        self, endpoint: str, data: Union[Dict, list, str] = None, params: Dict[str, Any] = None
    ) -> Any:
        """Универсальный POST для любых 1C эндпоинтов."""
        response = await self.post(endpoint, data, params)
        logger.info(f"====: {response.content}")
        return response.content

    async def put_endpoint(
        self, endpoint: str, data: Union[Dict, list, str] = None, params: Dict[str, Any] = None
    ) -> Any:
        """Универсальный PUT для любых 1C эндпоинтов."""
        return await self.put(endpoint, data, params)

    async def delete_endpoint(self, endpoint: str, params: Dict[str, Any] = None) -> Any:
        """Универсальный DELETE для любых 1C эндпоинтов."""
        return await self.delete(endpoint, params)

    async def patch_endpoint(
        self, endpoint: str, data: Union[Dict, list, str] = None, params: Dict[str, Any] = None
    ) -> Any:
        """Универсальный PATCH для любых 1C эндпоинтов."""
        return await self.patch(endpoint, data, params)

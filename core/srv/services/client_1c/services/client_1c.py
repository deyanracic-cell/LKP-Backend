"""Сервис Client1C для взаимодействия с API 1C."""

import abc
from enum import Enum
from typing import Any, Dict, Union

from fastapi import status
from loguru import logger
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse

from core.srv.func.http_client import AbstractAsyncHTTP
from core.srv.func.url import url_concat
from core.srv.messages_log import AbstractLogger


class MethodResult(int, Enum):
    """Enum для определения типа возвращаемого значения методов сервиса 1C."""

    JSONResponse = 0
    Data = 1


class AbstractClient1c(abc.ABC):
    """Абстрактный базовый класс для клиентского сервиса 1C.

    Этот класс определяет интерфейс для взаимодействия с API endpoint'ами 1C.
    Все конкретные реализации должны реализовать HTTP-методы (GET, POST, PUT, DELETE, PATCH).
    """

    @abc.abstractmethod
    async def get(self, url: str, method_result: MethodResult, params: dict = None):
        """Выполнить GET-запрос к сервисам 1C.

        Args:
            url: URL endpoint'а
            method_result: Тип возвращаемого результата (JSONResponse или Data)
            params: Query-параметры

        Returns:
            Данные ответа или JSONResponse в зависимости от method_result
        """

    @abc.abstractmethod
    async def post(self, url: str, data: Union[Dict, list, str] = None, params: dict = None):
        """Выполнить POST-запрос к сервисам 1C.

        Args:
            url: URL endpoint'а
            data: Данные тела запроса
            params: Query-параметры

        Returns:
            Данные ответа
        """

    @abc.abstractmethod
    async def put(self, url: str, data: Union[Dict, list, str] = None, params: dict = None):
        """Выполнить PUT-запрос к сервисам 1C.

        Args:
            url: URL endpoint'а
            data: Данные тела запроса
            params: Query-параметры

        Returns:
            Данные ответа
        """

    @abc.abstractmethod
    async def delete(self, url: str, params: dict = None):
        """Выполнить DELETE-запрос к сервисам 1C.

        Args:
            url: URL endpoint'а
            params: Query-параметры

        Returns:
            Данные ответа
        """

    @abc.abstractmethod
    async def patch(self, url: str, data: Union[Dict, list, str] = None, params: dict = None):
        """Выполнить PATCH-запрос к сервисам 1C.

        Args:
            url: URL endpoint'а
            data: Данные тела запроса
            params: Query-параметры

        Returns:
            Данные ответа
        """

    @abc.abstractmethod
    def update_user_guid(self, user_guid: str):
        """Метод для добавления заголовка с гуидом пользователя ЛКП"""


class Client1cService(AbstractClient1c):
    """Конкретная реализация клиентского сервиса 1C.

    Этот сервис обрабатывает всю HTTP-коммуникацию с API endpoint'ами 1C,
    включая обработку ошибок, обработку ответов и логирование.
    """

    def __init__(
        self, authorization: str, api_client: AbstractAsyncHTTP, logger_instance: AbstractLogger, base_url: str = ""
    ):
        """Инициализировать сервис 1C.

        Args:
            authorization: Значение заголовка авторизации (например, 'Basic <token>')
            api_client: HTTP-клиент для выполнения запросов
            logger_instance: Логгер для записи операций
            base_url: Базовый URL для API 1C (опционально)
        """
        self.__api_client = api_client
        self.__logger = logger_instance
        self.__headers = {"Authorization": authorization}
        self.__base_url = base_url.rstrip("/") if base_url else ""

    @staticmethod
    def __handle_errors(code: int) -> None:
        """Обработать HTTP-коды ошибок из ответов 1C.

        Args:
            code: HTTP status code

        Raises:
            HTTPException: Если код ошибки требует специальной обработки
        """
        match code:
            case status.HTTP_401_UNAUTHORIZED:
                raise HTTPException(status_code=400, detail="ошибка авторизации сервера")
            case status.HTTP_404_NOT_FOUND:
                raise HTTPException(status_code=404, detail="не найдено")
            case status.HTTP_500_INTERNAL_SERVER_ERROR:
                raise HTTPException(status_code=400, detail="неожиданная ошибка")

    def _get_url(self, url: str) -> str:
        """Построить полный URL для endpoint'а.

        Args:
            url: Путь к endpoint'у или полный URL

        Returns:
            Полный URL для запроса
        """
        if not url:
            raise ValueError("URL не может быть пустым")

        # Если URL уже содержит схему, вернуть как есть
        if url.startswith("http://") or url.startswith("https://"):
            return url

        # Иначе конкатенировать с базовым URL
        return url_concat(self.__base_url, url) if self.__base_url else url

    async def get(self, url: str, method_result: MethodResult = MethodResult.JSONResponse, params: dict = None) -> Any:
        """Выполнить GET-запрос к сервису 1C.

        Args:
            url: URL endpoint'а
            method_result: Тип возвращаемого результата (JSONResponse или Data)
            params: Query-параметры

        Returns:
            Данные ответа или JSONResponse в зависимости от method_result
        """
        res = None
        try:
            logger.debug(f"1C GET-запрос: {url}, параметры: {params}")

            res = await self.__api_client.get(url=self._get_url(url), headers=self.__headers, params=params)

            status_code = res.get("status_code")

            # Обработать явные коды ошибок
            if status_code:
                self.__handle_errors(status_code)

            content = res.get("body")

            logger.info(f"Request to 1C: {url}")
            logger.info(f"Status from 1C: {status_code}")

            if status_code is None:
                res_error = res.get("error")
                if res_error is not None and hasattr(res_error, "message"):
                    err_mess = res_error.message
                elif res_error is not None:
                    err_mess = str(res_error)
                else:
                    err_mess = "Неизвестная ошибка соединения"

                logger.error(f"1C ошибка соединения: {err_mess}; url: {url}")
                self.__logger.error(message=f"Сообщение об ошибке: {err_mess}; url: {url}", definition="request_to_1c")

                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="недоступен сервер 1с")

            # Обработать HTTP-коды ошибок (4xx, 5xx)
            if status_code >= 400:
                logger.error(f"1C HTTP-ошибка: {status_code}; url: {url}")
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="недоступен сервер 1с")

        except HTTPException as e:
            logger.error(f"1C HTTPException: {e.detail}; url: {url}")
            if method_result == MethodResult.JSONResponse:
                res_body = res.get("body") if res else None
                return JSONResponse(
                    status_code=e.status_code,
                    content={
                        "resultCode": 1,
                        "messages": [e.detail] if res is None else [e.detail, res_body] if res_body else [e.detail],
                        "data": [],
                    },
                )
            else:
                raise

        except Exception as e:
            logger.error(f"1C неожиданная ошибка: {str(e)}; url: {url}")
            if method_result == MethodResult.JSONResponse:
                error_msg = e.args[0] if e.args else str(e)
                return JSONResponse(
                    status_code=400,
                    content={"resultCode": 1, "messages": ["недоступен сервер 1с", error_msg], "data": []},
                )
            else:
                raise

        # Обработать успешный ответ
        logger.debug(f"1C GET успешно: {url}")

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

    async def post(self, url: str, data: Union[Dict, list, str] = None, params: dict = None) -> Any:
        """Выполнить POST-запрос к сервису 1C.

        Args:
            url: URL endpoint'а
            data: Данные тела запроса (dict/list будут отправлены как JSON, str как сырые данные)
            params: Query-параметры

        Returns:
            Данные ответа

        Raises:
            HTTPException: Если запрос не удался или 1C вернул ошибку
        """
        _data = data if isinstance(data, str) else None
        _json = None if isinstance(data, str) else data

        try:
            logger.debug(f"1C POST-запрос: {url}")

            res = await self.__api_client.post(
                url=self._get_url(url), headers=self.__headers, data=_data, json=_json, params=params
            )

            status_code = res.get("status_code")
            self.__handle_errors(status_code)

            body = res.get("body")

            logger.info(f"Request to 1C: {url}")
            logger.info(f"Status from 1C: {status_code}")

            # Проверить ошибки уровня приложения 1C
            if isinstance(body, Dict) and body.get("error"):
                error_detail = (body.get("error") and body.get("messages", ["Неизвестная ошибка"])[0]) or str(
                    res.get("error")
                )
                logger.error(f"1C POST ошибка: {error_detail}; url: {url}")
                raise HTTPException(status_code=400, detail=error_detail)

            logger.debug(f"1C POST успешно: {url}")
            return body

        except HTTPException as e:
            logger.error(f"1C POST HTTPException: {e.detail}; url: {url}")
            raise HTTPException(status_code=e.status_code, detail=e.detail)
        except Exception as e:
            logger.error(f"1C POST неожиданная ошибка: {str(e)}; url: {url}")
            raise HTTPException(status_code=400, detail="недоступен сервер 1с")

    async def put(self, url: str, data: Union[Dict, list, str] = None, params: dict = None) -> Any:
        """Выполнить PUT-запрос к сервису 1C.

        Args:
            url: URL endpoint'а
            data: Данные тела запроса (dict/list будут отправлены как JSON, str как сырые данные)
            params: Query-параметры

        Returns:
            Данные ответа

        Raises:
            HTTPException: Если запрос не удался или 1C вернул ошибку
        """
        _data = data if isinstance(data, str) else None
        _json = None if isinstance(data, str) else data

        try:
            logger.debug(f"1C PUT-запрос: {url}")

            res = await self.__api_client.put(
                url=self._get_url(url), headers=self.__headers, data=_data, json=_json, params=params
            )

            status_code = res.get("status_code")
            self.__handle_errors(status_code)

            body = res.get("body")

            # Проверить ошибки уровня приложения 1C
            if isinstance(body, Dict) and body.get("error"):
                error_detail = (body.get("error") and body.get("messages", ["Неизвестная ошибка"])[0]) or str(
                    res.get("error")
                )
                logger.error(f"1C PUT ошибка: {error_detail}; url: {url}")
                raise HTTPException(status_code=400, detail=error_detail)

            logger.debug(f"1C PUT успешно: {url}")
            return body

        except HTTPException as e:
            logger.error(f"1C PUT HTTPException: {e.detail}; url: {url}")
            raise HTTPException(status_code=e.status_code, detail=e.detail)
        except Exception as e:
            logger.error(f"1C PUT неожиданная ошибка: {str(e)}; url: {url}")
            raise HTTPException(status_code=400, detail="недоступен сервер 1с")

    async def delete(self, url: str, params: dict = None) -> Any:
        """Выполнить DELETE-запрос к сервису 1C.

        Args:
            url: URL endpoint'а
            params: Query-параметры

        Returns:
            Данные ответа

        Raises:
            HTTPException: Если запрос не удался или 1C вернул ошибку
        """
        try:
            logger.debug(f"1C DELETE-запрос: {url}")

            res = await self.__api_client.delete(url=self._get_url(url), headers=self.__headers, params=params)

            status_code = res.get("status_code")
            self.__handle_errors(status_code)

            body = res.get("body")

            # Проверить ошибки уровня приложения 1C
            if isinstance(body, Dict) and body.get("error"):
                error_detail = (body.get("error") and body.get("messages", ["Неизвестная ошибка"])[0]) or str(
                    res.get("error")
                )
                logger.error(f"1C DELETE ошибка: {error_detail}; url: {url}")
                raise HTTPException(status_code=400, detail=error_detail)

            logger.debug(f"1C DELETE успешно: {url}")
            return body

        except HTTPException as e:
            logger.error(f"1C DELETE HTTPException: {e.detail}; url: {url}")
            raise HTTPException(status_code=e.status_code, detail=e.detail)
        except Exception as e:
            logger.error(f"1C DELETE неожиданная ошибка: {str(e)}; url: {url}")
            raise HTTPException(status_code=400, detail="недоступен сервер 1с")

    async def patch(self, url: str, data: Union[Dict, list, str] = None, params: dict = None) -> Any:
        """Выполнить PATCH-запрос к сервису 1C.

        Args:
            url: URL endpoint'а
            data: Данные тела запроса (dict/list будут отправлены как JSON, str как сырые данные)
            params: Query-параметры

        Returns:
            Данные ответа

        Raises:
            HTTPException: Если запрос не удался или 1C вернул ошибку
        """
        _data = data if isinstance(data, str) else None
        _json = None if isinstance(data, str) else data

        try:
            logger.debug(f"1C PATCH-запрос: {url}")

            res = await self.__api_client.patch(
                url=self._get_url(url), headers=self.__headers, data=_data, json=_json, params=params
            )

            status_code = res.get("status_code")
            self.__handle_errors(status_code)

            body = res.get("body")

            # Проверить ошибки уровня приложения 1C
            if isinstance(body, Dict) and body.get("error"):
                error_detail = (body.get("error") and body.get("messages", ["Неизвестная ошибка"])[0]) or str(
                    res.get("error")
                )
                logger.error(f"1C PATCH ошибка: {error_detail}; url: {url}")
                raise HTTPException(status_code=400, detail=error_detail)

            logger.debug(f"1C PATCH успешно: {url}")
            return body

        except HTTPException as e:
            logger.error(f"1C PATCH HTTPException: {e.detail}; url: {url}")
            raise HTTPException(status_code=e.status_code, detail=e.detail)
        except Exception as e:
            logger.error(f"1C PATCH неожиданная ошибка: {str(e)}; url: {url}")
            raise HTTPException(status_code=400, detail="недоступен сервер 1с")

    def update_user_guid(self, user_guid: str):
        self.__headers["X-User-GUID"] = user_guid

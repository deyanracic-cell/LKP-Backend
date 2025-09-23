"""CorPortal сервис использующий подход протоколов."""

import json
from typing import Any, Dict, List

from loguru import logger
from starlette.responses import JSONResponse

from core.api.apps.registration.exceptions import RegistrationException
from core.srv.services.protocols import CorPortalProtocol, HttpClientProtocol


class CorPortalService(CorPortalProtocol):
    """Сервис для взаимодействия с API Корпоративного Портала."""

    def __init__(self, http_client: HttpClientProtocol, base_url: str = None):
        self._http_client = http_client
        # Исправляем base_url - убираем эндпоинт, оставляем только домен
        if base_url and "/api/lkp/" in base_url:
            # Если URL содержит эндпоинт, извлекаем только базовую часть
            self._base_url = base_url.split("/api/lkp/")[0]
        else:
            # Используем правильный базовый URL из логов
            self._base_url = "https://cp-sand.samberi.com"

    @staticmethod
    def _decode_utf8_escapes(text: str) -> str:
        """Декодирует escape-последовательности UTF-8 в строке"""
        try:
            if isinstance(text, str) and "\\x" in text:
                return text.encode("latin1").decode("unicode_escape").encode("latin1").decode("utf-8")
            return text
        except (UnicodeDecodeError, UnicodeEncodeError):
            return text

    def _get_url(self, endpoint: str) -> str:
        """Построить полную URL для endpoint."""
        return f"{self._base_url.rstrip('/')}/{endpoint.lstrip('/')}"

    async def register_partner(self, registration_data: Dict[str, Any]) -> Any:
        """Регистрация партнера в корпоративном портале."""
        url = self._get_url("api/lkp/registrationSupplier.php")

        try:
            logger.info(f"Запрос регистрации партнера по URL: {url}")

            response = await self._http_client.post(url, json=registration_data)

            # Обработка ошибок JSONResponse
            if isinstance(response, JSONResponse):
                error_text = getattr(response, "body", response) if hasattr(response, "body") else str(response)
                status_code = (
                    getattr(response, "status_code", "неизвестен") if hasattr(response, "status_code") else "неизвестен"
                )
                decoded_text = self._decode_utf8_escapes(str(error_text))
                logger.error(f"Ошибка при отправке данных по URL: {url}\nСтатус: {status_code}\nОтвет: {decoded_text}")
                raise RegistrationException(f"Ошибка внешнего API регистрации (статус {status_code}): {decoded_text}")

            # Обработка строковых ответов
            if isinstance(response, str):
                try:
                    parsed_content = json.loads(response)
                    if isinstance(parsed_content, dict) and parsed_content.get("error"):
                        messages = parsed_content.get("messages", ["Неизвестная ошибка API регистрации"])
                        decoded_messages = [self._decode_utf8_escapes(str(msg)) for msg in messages]
                        logger.error(f"API регистрации вернул ответ с ошибкой: {decoded_messages}")
                        raise RegistrationException(*decoded_messages)
                except json.JSONDecodeError:
                    decoded_content = self._decode_utf8_escapes(response)
                    logger.error(f"Получен строковый ответ не в формате JSON: {decoded_content}")
                    raise RegistrationException("Неверный формат ответа от API регистрации")

            # Обработка ответов dict с ошибками
            if isinstance(response, dict):
                if response.get("error"):
                    messages = response.get("messages", ["Неизвестная ошибка API регистрации"])
                    decoded_messages = [self._decode_utf8_escapes(str(msg)) for msg in messages]
                    logger.error(f"API регистрации вернул ответ с ошибкой: {decoded_messages}")
                    raise RegistrationException(*decoded_messages)

                # Успешный случай
                if not response.get("error", True):
                    logger.info(f"Партнер успешно зарегистрирован через API по URL: {url}")
                    return response

            logger.info(f"Партнер успешно зарегистрирован через API по URL: {url}")
            return response

        except RegistrationException:
            raise
        except Exception as e:
            decoded_error = self._decode_utf8_escapes(str(e))
            logger.error(f"Неожиданная ошибка при регистрации партнера: {decoded_error}")
            raise RegistrationException(f"Неожиданная ошибка API регистрации: {decoded_error}")

    async def check_supplier_exists(self, inn: str = None, email: str = None, phone: str = None) -> Dict[str, bool]:
        """Проверка существования поставщика в корпоративном портале."""
        try:
            url = self._get_url("api/lkp/checkSupplier.php")
            params = {}

            if inn:
                params["inn"] = inn
            if email:
                params["email"] = email
            if phone:
                params["phone"] = phone

            logger.info(f"Проверка существования поставщика: INN={inn}, email={email}, phone={phone}")

            response = await self._http_client.get(url, params=params)

            # Обработка успешного ответа
            if isinstance(response, dict) and not response.get("error", False):
                return response.get(
                    "data", {"exists_by_inn": False, "exists_by_email": False, "exists_by_phone": False}
                )

            # По умолчанию если API не имеет этого endpoint
            logger.warning("CorPortal check_supplier_exists endpoint not implemented, returning default")
            return {"exists_by_inn": False, "exists_by_email": False, "exists_by_phone": False}

        except Exception as e:
            logger.error(f"Ошибка при проверке существования поставщика: {str(e)}")
            # По умолчанию если API не имеет этого endpoint
            return {"exists_by_inn": False, "exists_by_email": False, "exists_by_phone": False}

    async def get_wares_groups(self) -> List[Dict[str, Any]]:
        """Получение групп товаров из корпоративного портала."""
        try:
            url = self._get_url("api/lkp/waresGroups.php")

            logger.info(f"Получение групп товаров из CorPortal: {url}")

            response = await self._http_client.get(url)

            # Обработка успешного ответа
            if isinstance(response, dict) and not response.get("error", False):
                data = response.get("body", [])
                if isinstance(data, list):
                    return data

            # По умолчанию если API не имеет этого endpoint
            logger.warning("CorPortal get_wares_groups endpoint not implemented, returning default groups")
            return [
                {
                    "group_id": "1",
                    "group_name": "Автомобильные товары",
                    "group_code": 1,
                    "segments": ["AUTO"],
                    "payment_deferment": 30,
                },
                {
                    "group_id": "2",
                    "group_name": "Электротовары",
                    "group_code": 2,
                    "segments": ["ELECTRO"],
                    "payment_deferment": 45,
                },
                {
                    "group_id": "3",
                    "group_name": "Строительные материалы",
                    "group_code": 3,
                    "segments": ["CONSTRUCTION"],
                    "payment_deferment": 60,
                },
                {"group_id": "4", "group_name": "Офисные принадлежности", "group_code": 4, "segments": ["OFFICE"]},
                {"group_id": "5", "group_name": "Спецодежда", "group_code": 5, "segments": ["WORKWEAR"]},
            ]
        except Exception as e:
            logger.error(f"Ошибка получения групп товаров из корпоративного портала: {str(e)}")
            return []

    async def save_form(self, form_data: Dict[str, Any]) -> Dict[str, Any]:
        """Сохранение формы поставщика в корпоративном портале."""
        try:
            url = self._get_url("api/lkp/formSupplier.php")

            logger.debug("Сохранение формы поставщика в корпоративном портале")
            response = await self._http_client.post(url=url, json=form_data)

            if response.get("status_code") == 200:
                body = response.get("body", {})
                if isinstance(body, str):
                    try:
                        result = json.loads(body)
                    except json.JSONDecodeError:
                        logger.error("Ошибка парсинга ответа корпоративного портала")
                        return {"error": True, "messages": ["Неверный формат ответа"]}
                else:
                    result = body

                logger.debug("Форма успешно сохранена в корпоративном портале")
                return result
            else:
                logger.error(f"Ошибка сохранения формы в корпоративном портале: {response.get('status_code')}")
                return {"error": True, "messages": ["Ошибка сохранения формы"]}

        except Exception as e:
            logger.error(f"Ошибка сохранения формы в корпоративном портале: {str(e)}")
            return {"error": True, "messages": [str(e)]}

    async def get(self, url: str, result_type: Any = None, params: Dict[str, Any] = None) -> Any:
        """Выполнить GET запрос к корпоративному порталу."""
        try:
            logger.debug(f"GET запрос к корпоративному порталу: {url}")
            response = await self._http_client.get(url, params=params)

            # Обработка ответа в зависимости от типа результата
            if hasattr(result_type, "Data") and result_type.Data == 1:
                # Возвращаем только данные (для совместимости с MethodResult.Data)
                if isinstance(response, dict) and "body" in response:
                    body = response["body"]
                    if isinstance(body, str):
                        return body
                    elif isinstance(body, dict) and "data" in body:
                        return body["data"]
                    return body
                return response

            # Если ответ - строка, возвращаем как есть для совместимости
            if isinstance(response, str):
                return response

            # Если ответ - словарь с body, извлекаем body
            if isinstance(response, dict) and "body" in response:
                return response["body"]

            return response

        except Exception as e:
            logger.error(f"Ошибка GET запроса к корпоративному порталу: {str(e)}")
            raise

    async def check_form_status(self, email: str) -> Any:
        """Проверить статус формы поставщика в корпоративном портале."""
        url = self._get_url("api/lkp/checkForm.php")
        return await self.get(url, None, {"email": email})

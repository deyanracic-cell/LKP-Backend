"""CorPortal сервис использующий подход протоколов."""

import json
from typing import Any, Dict, List, Optional

from loguru import logger
from starlette.responses import JSONResponse

from core.api.apps.registration.exceptions import RegistrationException
from core.srv.config import LKP_CORPORTAL_URL
from core.srv.services.protocols import CorPortalProtocol, HttpClientProtocol


class CorPortalService(CorPortalProtocol):
    """Сервис для взаимодействия с API Корпоративного Портала."""

    def __init__(self, http_client: HttpClientProtocol, base_url: Optional[str] = None):
        self._http_client = http_client

        if base_url is None:
            self._base_url = LKP_CORPORTAL_URL
        elif "/api/lkp/" in base_url:
            self._base_url = base_url.split("/api/lkp/")[0]
        else:
            self._base_url = base_url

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
                    "body",
                    {"status": False},
                )

            logger.error(f"CorPortal check_supplier_exists API error: {response}")
            return {"status": False}

        except Exception as e:
            logger.error(f"Ошибка при проверке существования поставщика: {str(e)}")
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

            # Если API вернул ошибку или пустые данные
            logger.error(f"CorPortal get_wares_groups API вернул ошибку или пустые данные: {response}")
            return []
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

    async def get_password(self, email: str, company: int) -> Optional[str]:
        """Получить пароль пользователя из корпоративного портала для интеграции с 1C.

        Args:
            email: Email пользователя
            company: ID компании

        Returns:
            Пароль пользователя или None в случае ошибки

        Raises:
            Exception: При ошибке запроса к API
        """
        try:
            url = self._get_url("api/lkp/password.php")
            params = {"email": email, "company": str(company)}

            logger.info(f"Получение пароля пользователя из CorPortal: email={email}, company={company}")

            response = await self._http_client.get(url, params=params)

            # Обработка успешного ответа
            if isinstance(response, dict):
                body = response.get("body", {})
                data = json.loads(body)
                if isinstance(data, dict) and "password" in data:
                    logger.info(f"Пароль успешно получен из CorPortal для email={email}")
                    return data["password"]

                # Если ошибка в ответе
                if response.get("error"):
                    messages = response.get("messages", ["Ошибка получения пароля"])
                    logger.error(f"CorPortal get_password API error: {messages}")
                    return None

            logger.error(f"CorPortal get_password API вернул неожиданный формат: {response}")
            return None

        except Exception as e:
            logger.error(f"Ошибка при получении пароля из корпоративного портала: {str(e)}")
            return None

    async def delete_user(self, inn: str, name: str, fio: str, phone: str, email: str) -> bool:
        """Удалить пользователя из корпоративного портала.

        Args:
            inn: ИНН организации
            name: Полное наименование организации
            fio: ФИО пользователя
            phone: Телефон пользователя
            email: Email пользователя

        Returns:
            True если удаление успешно (200 OK), иначе False

        Raises:
            Exception: При критических ошибках запроса
        """
        try:
            url = self._get_url("api/lkp/deleteUser.php")
            payload = {
                "inn": inn,
                "name": name,
                "user": {
                    "fio": fio,
                    "phone": phone,
                    "email": email,
                },
            }

            logger.info(f"Запрос на удаление пользователя из CorPortal: fio={fio}, inn={inn}")

            response = await self._http_client.post(url, json=payload)

            # Обработка успешного ответа
            if isinstance(response, dict):
                status_code = response.get("status_code")

                # Если status_code присутствует, проверяем его значение
                if status_code is not None:
                    if status_code == 200:
                        logger.info(f"Пользователь {fio} успешно удален из CorPortal (inn={inn})")
                        return True
                    else:
                        logger.error(f"CorPortal delete_user вернул status {status_code}: {response}")
                        return False

                # Fallback: если status_code отсутствует, проверяем наличие ошибки
                error = response.get("error")
                if not error or error is False:
                    logger.info(f"Пользователь {fio} успешно удален из CorPortal (inn={inn})")
                    return True

                logger.error(f"CorPortal delete_user вернул ошибку: {response}")
                return False

            logger.error(f"CorPortal delete_user API error: {response}")
            return False

        except Exception as e:
            logger.error(f"Ошибка при удалении пользователя из корпоративного портала: {str(e)}")
            return False

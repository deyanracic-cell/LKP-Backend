"""Corporate Portal HTTP клиент использующий подход наследования."""

import json
from typing import Any, Dict, List

from loguru import logger
from starlette.responses import JSONResponse

from core.api.apps.registration.exceptions import RegistrationException
from core.srv.config import LKP_CORPORTAL_AUTHORIZATION, LKP_CORPORTAL_URL
from core.utils.api_client import BaseAPIClient, TextUtilsMixin


class CorPortalHttpClient(BaseAPIClient, TextUtilsMixin):
    """HTTP клиент для API Корпоративного Портала использующий подход наследования."""

    def __init__(self):
        headers = {"Authorization": f"Basic {LKP_CORPORTAL_AUTHORIZATION}"}
        super().__init__(base_url=LKP_CORPORTAL_URL, headers=headers, timeout=18.0)

    async def register_partner(self, registration_data: Dict[str, Any]) -> Any:
        """Регистрация партнера в корпоративном портале."""
        try:
            logger.info("Запрос регистрации партнера")

            response = await self.post("api/supplier/registration", json=registration_data)

            # Handle JSONResponse errors
            if isinstance(response, JSONResponse):
                error_text = getattr(response, "body", response) if hasattr(response, "body") else str(response)
                status_code = (
                    getattr(response, "status_code", "неизвестен") if hasattr(response, "status_code") else "неизвестен"
                )
                logger.error(f"Ошибка регистрации партнера: {error_text}, статус: {status_code}")
                raise RegistrationException(f"Ошибка регистрации партнера: {error_text}")

            if response.get("status_code") == 200:
                body = response.get("body", {})
                if isinstance(body, str):
                    try:
                        content = json.loads(body)
                    except json.JSONDecodeError:
                        content = {"status": "success", "message": body}
                else:
                    content = body

                if content.get("error"):
                    error_msg = content.get("messages", [])
                    if isinstance(error_msg, list) and error_msg:
                        error_text = self._decode_utf8_escapes(str(error_msg[0]))
                    else:
                        error_text = self._decode_utf8_escapes(str(error_msg))
                    logger.error(f"Ошибка регистрации партнера: {error_text}")
                    raise RegistrationException(error_text)

                logger.info("Регистрация партнера успешно завершена")
                return content
            else:
                error_body = response.get("body", "Неизвестная ошибка")
                logger.error(f"Ошибка HTTP {response.get('status_code')}: {error_body}")
                raise RegistrationException(f"Ошибка HTTP {response.get('status_code')}: {error_body}")

        except RegistrationException:
            raise
        except Exception as e:
            logger.error(f"Неожиданная ошибка в register_partner: {str(e)}", exc_info=True)
            raise RegistrationException(f"Не удалось зарегистрировать партнера: {str(e)}")

    async def check_supplier_exists(self, inn: str = None, email: str = None, phone: str = None) -> Dict[str, bool]:
        """Проверка существования поставщика в корпоративном портале."""
        try:
            params = {}
            if inn:
                params["inn"] = inn
            if email:
                params["email"] = email
            if phone:
                params["phone"] = phone

            logger.info(f"Проверка существования поставщика: INN={inn}, email={email}, phone={phone}")

            response = await self.get("api/supplier/check", params=params)

            if response.get("status_code") == 200:
                body = response.get("body", {})
                if isinstance(body, str):
                    try:
                        result = json.loads(body)
                    except json.JSONDecodeError:
                        result = {"exists_by_inn": False, "exists_by_email": False, "exists_by_phone": False}
                else:
                    result = body

                return result
            else:
                logger.error(f"Ошибка проверки поставщика: {response.get('status_code')}")
                return {"exists_by_inn": False, "exists_by_email": False, "exists_by_phone": False}

        except Exception as e:
            logger.error(f"Ошибка при проверке существования поставщика: {str(e)}")
            return {"exists_by_inn": False, "exists_by_email": False, "exists_by_phone": False}

    async def get_wares_groups(self) -> List[Dict[str, Any]]:
        """Получение групп товаров из корпоративного портала."""
        try:
            logger.info("Получение групп товаров из корпоративного портала")

            response = await self.get("api/wares/groups")

            if response.get("status_code") == 200:
                body = response.get("body", [])
                if isinstance(body, str):
                    try:
                        data = json.loads(body)
                    except json.JSONDecodeError:
                        data = []
                else:
                    data = body

                # Ensure we return a list
                if not isinstance(data, list):
                    data = []

                logger.info(f"Получено {len(data)} групп товаров")
                return data
            else:
                logger.error(f"Ошибка получения групп товаров: {response.get('status_code')}")
                return []

        except Exception as e:
            logger.error(f"Ошибка при получении групп товаров: {str(e)}")
            return []

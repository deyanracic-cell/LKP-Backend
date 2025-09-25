"""Сервис для отправки SMS сообщений."""

import json
from typing import Any, Dict

from loguru import logger

from core.srv.services.protocols import HttpClientProtocol, SmsProtocol


class SmsService(SmsProtocol):
    """Сервис для отправки SMS сообщений."""

    def __init__(self, http_client: HttpClientProtocol, base_url: str, login: str, password: str):
        self._http_client = http_client
        self._base_url = base_url
        self._login = login
        self._password = password

    async def send_sms(self, phone: str, message: str) -> bool:
        """Отправить SMS сообщение на номер телефона."""
        try:
            url = (
                f"{self._base_url}/Sms/Send?Login={self._login}"
                f"&Password={self._password}"
                f"&DestinationAddress={phone}"
                f"&SourceAddress=Clubberi"
                f"&Data={message}"
            )

            logger.debug(f"Отправка SMS на номер: {phone}")
            response = await self._http_client.post(url=url)

            if response.get("status_code") == 200:
                logger.debug(f"SMS успешно отправлено на: {phone}")
                return True
            else:
                logger.error(f"Ошибка отправки SMS на {phone}: {response.get('status_code')}")
                return False

        except Exception as e:
            logger.error(f"Ошибка отправки SMS на {phone}: {str(e)}")
            return False

    async def get_sms_status(self, phone: str, code: str) -> Dict[str, Any]:
        """Получить статус доставки SMS."""
        # FIXME-004: Метод get_sms_status нужно реализовать, когда будет известен API endpoint
        # Пока возвращаем заглушку
        logger.debug(f"Проверка статуса SMS для телефона: {phone}, код: {code}")
        return {"phone": phone, "code": code, "status": "unknown", "message": "Статус SMS недоступен"}

    @staticmethod
    def parse_sms_response(text: str) -> Dict[str, Any]:
        """Парсинг ответа SMS сервиса."""
        try:
            response_data = json.loads(text)
            return {"success": True, "data": response_data}
        except json.JSONDecodeError:
            logger.error(f"Ошибка парсинга ответа SMS: {text}")
            return {"success": False, "error": "Неверный формат ответа SMS сервиса"}

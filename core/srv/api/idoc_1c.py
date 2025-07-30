import time

import requests
from loguru import logger

from core.srv.config import IDOC_1C_BASE_URL, IDOC_1C_PASSWORD, IDOC_1C_USER


class IDoc1cException(Exception):
    """Базовая ошибка сервиса СЭД 1С"""


class Idoc1C:

    def check_is_supplier(self, inn: str) -> bool:
        """Проверка, пользуется ли организация ЭДО Диадок"""
        start_time = time.time()
        url = f"{IDOC_1C_BASE_URL}/ExchangePortal/Supplier"
        params = {"inn": inn}

        timeout_idoc = 5

        logger.info(f"Starting check_is_supplier request for INN: {inn}, URL: {url}")
        logger.debug(f"Request params: {params}, timeout: {timeout_idoc}s")

        try:
            resp = requests.get(
                url,
                auth=(IDOC_1C_USER, IDOC_1C_PASSWORD),
                params=params,
                timeout=timeout_idoc,
            )

            request_duration = time.time() - start_time
            logger.info(
                f"HTTP request completed for INN: {inn}, duration: {request_duration:.3f}s, status: {resp.status_code}"
            )

            if resp.status_code != 200:
                logger.error(f"HTTP error for INN: {inn}, status: {resp.status_code}, response: {resp.text[:200]}")
                raise IDoc1cException(resp.text)

            response_text = resp.text.replace(" ", "")
            is_supplier = "is_supplier=true" in response_text

            total_duration = time.time() - start_time
            logger.info(
                f"check_is_supplier completed for INN: {inn}, result: {is_supplier}, "
                f"total duration: {total_duration:.3f}s"
            )
            logger.debug(f"Response snippet: {resp.text[:100]}")

            return is_supplier

        except requests.exceptions.Timeout:
            error_duration = time.time() - start_time
            logger.error(f"Timeout error for INN: {inn}, duration: {error_duration:.3f}s")
            raise IDoc1cException(f"Timeout при запросе к 1C для ИНН {inn}")
        except requests.exceptions.RequestException as e:
            error_duration = time.time() - start_time
            logger.error(f"Request error for INN: {inn}, duration: {error_duration:.3f}s, error: {str(e)}")
            raise IDoc1cException(f"Ошибка запроса к 1C для ИНН {inn}: {str(e)}")
        except Exception as e:
            error_duration = time.time() - start_time
            logger.error(f"Unexpected error for INN: {inn}, duration: {error_duration:.3f}s, error: {str(e)}")
            raise IDoc1cException(f"Неожиданная ошибка при запросе к 1C для ИНН {inn}: {str(e)}")

    def get_transport_cities(self):
        try:
            resp = requests.get(
                f"{IDOC_1C_BASE_URL}/ExchangePortal/TransportCities",
                auth=(IDOC_1C_USER, IDOC_1C_PASSWORD),
                timeout=5,
            )
        except Exception as e:
            raise IDoc1cException(e)
        if resp.status_code != 200:
            raise IDoc1cException(resp.text)

        return resp.json()

import abc
import asyncio
import dataclasses
import json
import time
from typing import Any, Dict, List, Optional

from loguru import logger
from starlette.responses import JSONResponse

from core.api.apps.auth.models import Service
from core.api.apps.registration.exceptions import RegistrationException
from core.api.apps.registration.models import PartnerType
from core.api.apps.registration.schemas.body import RegistrationPartnerBody
from core.api.apps.registration.schemas.data import PartnerByInnData, PartnerTypeData, ServiceData
from core.base.models import Legitimacy
from core.srv.api.idoc_1c import Idoc1C
from core.srv.config import LKP_CORPORTAL_URL, TOKEN_DADATA
from core.srv.db.mongodb import engine
from core.srv.func.func import keys_to_camelcase
from core.srv.func.http_client import AsyncBaseApi
from core.srv.jobs.load_wares_groups_from_kafka import UploadWaresGroupsAppContainer
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


@dataclasses.dataclass
class AbstractRegistration(abc.ABC):
    __client1C: AbstractClient1c
    __client_corportal: AbstractClient1c

    @abc.abstractmethod
    async def get_partner_types(self) -> List[PartnerTypeData]:
        """Метод для получения типов компаний для регистрации"""

    @abc.abstractmethod
    async def get_services(self) -> List[ServiceData]:
        """Метод для получения сервисов ЛКП"""

    @abc.abstractmethod
    async def get_data_by_inn(self, inn: str) -> Optional[PartnerByInnData]:
        """Метод для получения данных компании по инн"""

    @abc.abstractmethod
    async def registration_partner(self, body: RegistrationPartnerBody) -> bool:
        """Метод для регистрации пользователя"""

    @abc.abstractmethod
    async def get_bank_info(self, bic: str = None, inn: str = None) -> Dict[str, Any]:
        """Метод для получения информации о банке по БИК или ИНН"""

    @abc.abstractmethod
    async def check_supplier_exists(self, inn: str = None, email: str = None, phone: str = None) -> Dict[str, bool]:
        """Метод для проверки существования поставщика по email или по ИНН и телефону"""

    @abc.abstractmethod
    async def get_legitimacy_list(self) -> List[Dict[str, Any]]:
        """Метод для получения списка активных элементов легитимности, отсортированных по приоритету"""


class RegistrationService(AbstractRegistration):

    def __init__(self, client1c_container, client_corportal_container):
        self.__client1C = client1c_container.service()
        self.__client_corportal = client_corportal_container
        self.__dadata_client = AsyncBaseApi(
            headers={
                "Authorization": f"Token {TOKEN_DADATA}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            }
        )

    @staticmethod
    def _decode_utf8_escapes(text: str) -> str:
        """Декодирует escape-последовательности UTF-8 в строке"""
        try:
            if isinstance(text, str) and "\\x" in text:
                return text.encode("latin1").decode("unicode_escape").encode("latin1").decode("utf-8")
            return text
        except (UnicodeDecodeError, UnicodeEncodeError):
            return text

    async def get_partner_types(self):
        data = await engine.find(PartnerType, PartnerType.active == True)  # noqa
        if not data:
            data = [
                PartnerType(code="supplier", name="Поставщик"),
                PartnerType(code="outsourcing", name="Аутсорсинг"),
            ]
            await engine.save_all(data)

        return [PartnerTypeData(code=p_type.code, name=p_type.name) for p_type in data]

    async def get_services(self) -> List[ServiceData]:
        data = await engine.find(Service, Service.partner_view == True, sort=Service.title.asc())  # noqa

        return [
            ServiceData(code=service.code, title=service.title, description=service.description)
            for service in data
            if service.code != "supplier_form"
        ]

    async def _get_dadata_info_async(self, inn: str) -> Optional[Dict[str, Any]]:
        """Получение данных из DaData API с использованием асинхронного HTTP клиента"""
        try:
            url = "https://suggestions.dadata.ru/suggestions/api/4_1/rs/suggest/party"
            payload = {"query": inn, "count": 10}

            logger.debug(f"Starting async DaData request for INN: {inn}")
            response = await self.__dadata_client.post(url=url, json=payload)

            if response.get("status_code") == 200:
                response_data = json.loads(response["body"]) if isinstance(response["body"], str) else response["body"]
                result = response_data.get("suggestions", [])
                logger.debug(f"DaData async response length: {len(result)}")
                return result
            else:
                logger.error(f"DaData API error for INN: {inn}, status: {response.get('status_code')}")
                return None

        except Exception as e:
            logger.error(f"DaData API error for INN: {inn}, error: {str(e)}")
            return None

    async def _get_idoc_supplier_status_async(self, inn: str) -> Optional[bool]:
        """Проверка статуса поставщика через Idoc1C с обработкой ошибок"""
        try:
            idoc = Idoc1C()
            result = idoc.check_is_supplier(inn)
            return result
        except Exception as e:
            logger.error(f"Idoc1C API error for INN: {inn}, error: {str(e)}")
            return None

    def _process_dadata_response(self, result: List[Dict]) -> Dict[str, str]:
        """Обработка ответа DaData для извлечения нужных данных"""
        if not result or len(result) == 0:
            return {"short_name": "", "address": ""}

        short_name = ""
        name_info = result[0]["data"].get("name", {})
        for key in ("short_with_opf", "short", "full"):
            if key in name_info and name_info[key]:
                short_name = name_info[key]
                break

        address = ""
        address_info = result[0]["data"].get("address", {})
        for key in ("value", "unrestricted_value"):
            if key in address_info and address_info[key]:
                address = address_info[key]
                break

        return {"short_name": short_name, "address": address}

    async def get_data_by_inn(self, inn: str) -> Optional[PartnerByInnData]:
        """Метод для получения данных компании по инн с оптимизированной обработкой таймаутов"""
        start_time = time.time()
        logger.info(f"Starting optimized async get_data_by_inn for INN: {inn}")

        try:
            # Увеличенный общий таймаут для всей операции - 18 секунд
            return await asyncio.wait_for(self._execute_parallel_requests(inn, start_time), timeout=18.0)

        except asyncio.TimeoutError:
            total_duration = time.time() - start_time
            logger.error(f"Overall timeout for INN: {inn}, duration: {total_duration:.3f}s")
            raise RegistrationException("Превышено время ожидания при получении данных компании")
        except Exception as e:
            total_duration = time.time() - start_time
            logger.error(
                f"Unexpected error in get_data_by_inn for INN: {inn}, duration: {total_duration:.3f}s, error: {str(e)}"
            )
            logger.error(f"Exception type: {type(e).__name__}")
            raise

    async def _execute_parallel_requests(self, inn: str, start_time: float) -> Optional[Dict[str, Any]]:
        """Выполнение параллельных запросов к внешним API с увеличенными таймаутами"""
        logger.info(f"Starting async parallel requests for INN: {inn}")

        dadata_task = asyncio.create_task(self._get_dadata_info_async(inn))
        idoc_task = asyncio.create_task(self._get_idoc_supplier_status_async(inn))

        # Увеличенные таймауты для каждого сервиса
        try:
            dadata_result = await asyncio.wait_for(dadata_task, timeout=12.0)
        except asyncio.TimeoutError:
            logger.warning(f"DaData timeout for INN: {inn}")
            dadata_result = None
        except Exception as e:
            logger.error(f"DaData error for INN: {inn}, error: {str(e)}")
            dadata_result = None

        try:
            idoc_result = await asyncio.wait_for(idoc_task, timeout=10.0)
        except asyncio.TimeoutError:
            logger.warning(f"Idoc1C timeout for INN: {inn}")
            idoc_result = None
        except Exception as e:
            logger.error(f"Idoc1C error for INN: {inn}, error: {str(e)}")
            idoc_result = None

        # Graceful degradation: возвращаем частичные данные, если хотя бы один сервис отвечает
        company_info = (
            self._process_dadata_response(dadata_result) if dadata_result else {"short_name": "", "address": ""}
        )

        # Если DaData не вернул данных, возвращаем null
        if not dadata_result or len(dadata_result) == 0:
            total_duration = time.time() - start_time
            logger.info(f"No DaData results for INN: {inn}, total duration: {total_duration:.3f}s")
            return None

        # Формируем итоговый результат
        result_data = {
            "short_name": company_info["short_name"],
            "address": company_info["address"],
            "is_supplier": idoc_result if idoc_result is not None else False,
        }

        total_duration = time.time() - start_time
        logger.info(
            f"async get_data_by_inn completed successfully for INN: {inn}, total duration: {total_duration:.3f}s"
        )
        logger.debug(
            f"Result: short_name='{result_data['short_name']}', address='{result_data['address']}', "
            f"is_supplier={result_data['is_supplier']}"
        )

        return result_data

    async def registration_partner(self, body) -> dict:
        url = f"{LKP_CORPORTAL_URL}api/lkp/registrationSupplier.php"
        data = keys_to_camelcase(body.model_dump())
        del data["password"]

        try:
            logger.info(f"Запрос регистрации партнера по URL: {url}")

            content = await self.__client_corportal.post(url, data)

            if isinstance(content, JSONResponse):
                error_text = getattr(content, "body", content) if hasattr(content, "body") else str(content)
                status_code = (
                    getattr(content, "status_code", "неизвестен") if hasattr(content, "status_code") else "неизвестен"
                )
                decoded_text = self._decode_utf8_escapes(str(error_text))
                logger.error(f"Ошибка при отправке данных по URL: {url}\nСтатус: {status_code}\nОтвет: {decoded_text}")
                raise RegistrationException(f"Ошибка внешнего API регистрации (статус {status_code}): {decoded_text}")

            if isinstance(content, str):
                try:
                    parsed_content = json.loads(content)
                    if isinstance(parsed_content, dict) and parsed_content.get("error"):
                        messages = parsed_content.get("messages", ["Неизвестная ошибка API регистрации"])
                        decoded_messages = [self._decode_utf8_escapes(str(msg)) for msg in messages]
                        logger.error(f"API регистрации вернул ответ с ошибкой: {decoded_messages}")
                        raise RegistrationException(*decoded_messages)
                except json.JSONDecodeError:
                    decoded_content = self._decode_utf8_escapes(content)
                    logger.error(f"Получен строковый ответ не в формате JSON: {decoded_content}")
                    raise RegistrationException("Неверный формат ответа от API регистрации")

            if not content:
                logger.error("Получен пустой ответ от API регистрации")
                raise RegistrationException("При регистрации партнера произошла ошибка")

            if isinstance(content, dict) and content.get("error"):
                logger.error(f"API регистрации вернул ошибку в ответе: {content}")
                raise RegistrationException(*content.get("messages", ["Ошибка при регистрации партнера"]))

            logger.info("Регистрация партнера успешно завершена")
            return content

        except RegistrationException:
            raise
        except Exception as e:
            logger.error(f"Неожиданная ошибка в registration_partner: {str(e)}", exc_info=True)
            raise RegistrationException(f"Не удалось зарегистрировать партнера: {str(e)}")

    async def get_wares_groups(self) -> List[Dict]:
        url = f"{LKP_CORPORTAL_URL}api/lkp/waresGroups.php"

        try:
            logger.info(f"Запрос групп товаров из: {url}")

            mongo_service = UploadWaresGroupsAppContainer.service()
            data = await self.__client_corportal.get(url, MethodResult.Data)

            if isinstance(data, JSONResponse):
                error_text = getattr(data, "body", data) if hasattr(data, "body") else str(data)
                status_code = (
                    getattr(data, "status_code", "неизвестен") if hasattr(data, "status_code") else "неизвестен"
                )
                decoded_text = self._decode_utf8_escapes(str(error_text))
                logger.error(f"Ошибка при отправке данных по URL: {url}\nСтатус: {status_code}\nОтвет: {decoded_text}")
                raise RegistrationException(f"Ошибка внешнего API групп товаров (статус {status_code}): {decoded_text}")

            if isinstance(data, str):
                try:
                    parsed_data = json.loads(data)
                    if isinstance(parsed_data, dict) and parsed_data.get("error"):
                        messages = parsed_data.get("messages", ["Неизвестная ошибка API групп товаров"])
                        decoded_messages = [self._decode_utf8_escapes(str(msg)) for msg in messages]
                        logger.error(f"API групп товаров вернул ответ с ошибкой: {decoded_messages}")
                        raise RegistrationException(*decoded_messages)
                except json.JSONDecodeError:
                    decoded_data = self._decode_utf8_escapes(data)
                    logger.error(f"Получен строковый ответ не в формате JSON от API групп товаров: {decoded_data}")
                    raise RegistrationException("Неверный формат ответа от API групп товаров")

            if not isinstance(data, (list, tuple)):
                logger.error(f"Ожидался список/кортеж групп товаров, получен {type(data)}: {data}")
                raise RegistrationException("Неверный формат данных от API групп товаров")

            logger.info(f"Успешно получено {len(data)} групп товаров")

            for item in data:
                segments = item.get("segments", [])
                segment_number = segments[0] if len(segments) > 0 else None
                existing_group = await mongo_service._wares_group_repository.get_by_segment_or_groupcode(
                    segment_number=segment_number,
                    group_code=item.get("group_code"),
                )
                if existing_group:
                    item["paymentDeferment"] = existing_group.deferral

            return data

        except RegistrationException:
            raise
        except Exception as e:
            logger.error(f"Неожиданная ошибка в get_wares_groups: {str(e)}", exc_info=True)
            raise RegistrationException(f"Не удалось получить группы товаров: {str(e)}")

    async def get_bank_info(self, bic: str = None, inn: str = None) -> Dict[str, Any]:
        """Получение информации о банке из DaData API с использованием асинхронного клиента"""
        try:
            url = "https://suggestions.dadata.ru/suggestions/api/4_1/rs/findById/bank"
            payload = {"query": bic or inn}

            logger.debug(f"Starting async bank request for BIC: {bic}, INN: {inn}")
            response = await asyncio.wait_for(self.__dadata_client.post(url=url, json=payload), timeout=12.0)

            if response.get("status_code") == 200:
                response_data = json.loads(response["body"]) if isinstance(response["body"], str) else response["body"]
                suggestions = response_data.get("suggestions", [])
                return suggestions[0] if suggestions else None
            else:
                logger.error(f"DaData bank API error for BIC: {bic}, INN: {inn}, status: {response.get('status_code')}")
                return None

        except asyncio.TimeoutError:
            logger.error(f"DaData bank API timeout for BIC: {bic}, INN: {inn}")
            raise RegistrationException("Превышено время ожидания при получении информации о банке")
        except Exception as e:
            logger.error(f"DaData bank API error for BIC: {bic}, INN: {inn}, error: {str(e)}")
            raise RegistrationException(f"Ошибка при получении информации о банке: {str(e)}")

    async def check_supplier_exists(self, inn: str = None, email: str = None, phone: str = None) -> Dict[str, bool]:
        """
        Проверяет существование поставщика по email или по ИНН и телефону
        """
        if not email and not (inn and phone):
            raise RegistrationException("Необходимо указать email или ИНН и телефон поставщика")

        url = f"{LKP_CORPORTAL_URL}api/lkp/checkSupplier.php"
        params = {}

        if email:
            params["email"] = email
        elif inn and phone:
            params["inn"] = inn
            params["phone"] = phone

        try:
            response = await self.__client_corportal.get(url, MethodResult.Data, params=params)

            data = json.loads(response)
            if not data:
                return {"status": False}

            return data
        except Exception as e:
            raise RegistrationException(f"Ошибка при проверке существования поставщика: {str(e)}")

    async def get_legitimacy_list(self) -> List[Dict[str, Any]]:
        """
        Получает список активных элементов легитимности, отсортированных по приоритету
        """
        try:
            legitimacy_items = await engine.find(
                Legitimacy, Legitimacy.enabled == True, sort=Legitimacy.priority.asc()  # noqa
            )

            return [
                {
                    "id": str(item.id),
                    "name": item.name,
                    "html": item.innerHTML,
                    "priority": item.priority,
                }
                for item in legitimacy_items
            ]
        except Exception as e:
            raise RegistrationException(f"Ошибка при получении списка легитимности: {str(e)}")

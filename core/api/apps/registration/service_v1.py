import abc
import asyncio
import json
import logging
import time
from typing import TYPE_CHECKING, Any, Dict, List, Optional

if TYPE_CHECKING:
    from core.api.apps.auth.service_v1 import AuthService
    from core.api.apps.user_managers.service_v1 import UserManagersService

from core.api.apps.auth.models import Role, Service
from core.api.apps.auth.schemas.data import TokenData
from core.api.apps.registration.exceptions import RegistrationException
from core.api.apps.registration.models import PartnerType
from core.api.apps.registration.schemas.body import RegistrationPartnerBody
from core.api.apps.registration.schemas.data import PartnerByInnData, PartnerTypeData, ServiceData
from core.api.apps.user_managers.schemas.responses import NewUserScheme
from core.base.models import Legitimacy
from core.srv.db.mongodb import engine
from core.srv.db.repositories.wares_group import WaresGroupMongoRepository
from core.srv.func.func import get_user_from_login, keys_to_camelcase
from core.srv.security.security import get_password_hash, get_password_salt_hash
from core.srv.services.protocols import Client1cProtocol, CorPortalProtocol, DaDataProtocol, IdocProtocol


class AbstractRegistration(abc.ABC):
    """Абстрактный базовый класс для сервиса регистрации."""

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

    @abc.abstractmethod
    async def get_wares_groups(self) -> List[Dict[str, Any]]:
        """Метод для получения групп товаров"""


class RegistrationService(AbstractRegistration):
    """Реализация сервиса регистрации с использованием протоколов внешних сервисов."""

    logger = logging.getLogger(__name__)

    def __init__(
        self,
        client1c_service: Client1cProtocol,
        corportal_service: CorPortalProtocol,
        dadata_service: DaDataProtocol,
        idoc_service: IdocProtocol,
        wares_group_repository: WaresGroupMongoRepository,
    ):
        self._client1c = client1c_service
        self._corportal = corportal_service
        self._dadata = dadata_service
        self._idoc = idoc_service
        self._wares_group_repository = wares_group_repository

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
        data = await engine.find(Service, Service.partner_view == True)  # noqa
        sorted_data = sorted(data, key=lambda x: x.title)

        return [
            ServiceData(
                code=service.code,
                title=service.title,
                description=service.description,
                code_1c=service.code_1c or "",
            )
            for service in sorted_data
            if service.code != "supplier_form"
        ]

    async def _get_dadata_info_async(self, inn: str) -> Optional[Dict[str, Any]]:
        """Получение данных из DaData API с использованием асинхронного HTTP клиента"""
        try:
            self.logger.debug(f"Запуск асинхронного запроса DaData для ИНН: {inn}")
            result = await self._dadata.suggest_party(inn, count=10)
            self.logger.debug(f"Длина ответа DaData: {len(result) if result else 0}")
            return result
        except Exception as e:
            self.logger.error(f"Ошибка DaData API для ИНН: {inn}, ошибка: {str(e)}")
            return None

    async def _get_idoc_supplier_status_async(self, inn: str) -> Optional[bool]:
        """Проверка статуса поставщика через Idoc1C с обработкой ошибок"""
        try:
            result = await self._idoc.check_supplier_status(inn)
            return result
        except Exception as e:
            self.logger.error(f"Ошибка Idoc1C API для ИНН: {inn}, ошибка: {str(e)}")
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
        self.logger.info(f"Запуск оптимизированного async get_data_by_inn для ИНН: {inn}")

        try:
            # Увеличенный общий таймаут для всей операции - 18 секунд
            return await asyncio.wait_for(self._execute_parallel_requests(inn, start_time), timeout=18.0)

        except asyncio.TimeoutError:
            total_duration = time.time() - start_time
            self.logger.error(f"Общий таймаут для ИНН: {inn}, длительность: {total_duration:.3f}s")
            raise RegistrationException("Превышено время ожидания при получении данных компании")
        except Exception as e:
            total_duration = time.time() - start_time
            self.logger.error(
                f"Неожиданная ошибка get_data_by_inn для ИНН: {inn}, "
                f"длительность: {total_duration:.3f}s, ошибка: {str(e)}"
            )
            self.logger.error(f"Тип исключения: {type(e).__name__}")
            raise

    async def _execute_parallel_requests(self, inn: str, start_time: float) -> Optional[Dict[str, Any]]:
        """Выполнение параллельных запросов к внешним API с увеличенными таймаутами"""
        self.logger.info(f"Запуск параллельных async запросов для ИНН: {inn}")

        dadata_task = asyncio.create_task(self._get_dadata_info_async(inn))
        idoc_task = asyncio.create_task(self._get_idoc_supplier_status_async(inn))

        # Увеличенные таймауты для каждого сервиса
        try:
            dadata_result = await asyncio.wait_for(dadata_task, timeout=12.0)
        except asyncio.TimeoutError:
            self.logger.warning(f"Таймаут DaData для ИНН: {inn}")
            dadata_result = None
        except Exception as e:
            self.logger.error(f"Ошибка DaData для ИНН: {inn}, ошибка: {str(e)}")
            dadata_result = None

        try:
            idoc_result = await asyncio.wait_for(idoc_task, timeout=10.0)
        except asyncio.TimeoutError:
            self.logger.warning(f"Таймаут Idoc1C для ИНН: {inn}")
            idoc_result = None
        except Exception as e:
            self.logger.error(f"Ошибка Idoc1C для ИНН: {inn}, ошибка: {str(e)}")
            idoc_result = None

        # Плавная деградация: возвращаем частичные данные, если хотя бы один сервис отвечает
        company_info = (
            self._process_dadata_response(dadata_result) if dadata_result else {"short_name": "", "address": ""}
        )

        # Если DaData не вернул данных, возвращаем null
        if not dadata_result or len(dadata_result) == 0:
            total_duration = time.time() - start_time
            self.logger.info(f"Нет результатов DaData для ИНН: {inn}, общая длительность: {total_duration:.3f}s")
            return None

        # Формируем итоговый результат
        result_data = {
            "short_name": company_info["short_name"],
            "address": company_info["address"],
            "is_supplier": idoc_result if idoc_result is not None else False,
        }

        total_duration = time.time() - start_time
        self.logger.info(
            f"async get_data_by_inn успешно завершён для ИНН: {inn}, общая длительность: {total_duration:.3f}s"
        )
        self.logger.debug(
            f"Результат: short_name='{result_data['short_name']}', address='{result_data['address']}', "
            f"is_supplier={result_data['is_supplier']}"
        )

        return result_data

    async def registration_partner(self, body) -> dict:
        data = keys_to_camelcase(body.model_dump())
        del data["password"]

        try:
            self.logger.info("Запрос регистрации партнера")
            content = await self._corportal.register_partner(data, user_id=body.email)
            self.logger.info("Регистрация партнера успешно завершена")
            return content

        except RegistrationException:
            raise
        except Exception as e:
            self.logger.error(f"Неожиданная ошибка в registration_partner: {str(e)}", exc_info=True)
            raise RegistrationException(f"Не удалось зарегистрировать партнера: {str(e)}")

    async def register_partner_full(
        self,
        body: RegistrationPartnerBody,
        user_managers_service: "UserManagersService",
        auth_service: "AuthService",
    ) -> tuple[dict, TokenData]:
        """Регистрация партнера в КорПортале, создание пользователя, назначение роли, возвращение токенов."""
        if body.password:
            body.hashed_password = get_password_salt_hash(body.password)

        response = await self.registration_partner(body)
        questionnaire_required = response.get("body", {}).get("questionnaire", False)

        users_data = NewUserScheme(
            supplier_codes=[],
            email=body.email,
            password=get_password_hash(body.password) if body.password else None,
            phone=body.phone,
            full_name=body.name,
            questionnaire_required=questionnaire_required,
            inn=body.inn,
            type=body.type,
        )
        users = await user_managers_service.create_users_handler([users_data])
        tokens = await auth_service.login_virtual(users[0].login)

        user = await get_user_from_login(users[0].login)
        role = await engine.find_one(Role, Role.name == "supplier_form")
        if role:
            user.roles = [role.id]
            await engine.save(user)

        return response, tokens

    async def get_wares_groups(self) -> List[Dict]:
        """Получение групп товаров из корпоративного портала."""
        try:
            self.logger.info("Получение групп товаров из корпоративного портала")
            data = await self._corportal.get_wares_groups()

            # Обрабатываем каждый элемент, сохраняя все исходные данные
            for item in data:
                if isinstance(item, dict):
                    if not item.get("group_id") and item.get("id"):
                        item["group_id"] = item["id"]
                    if not item.get("group_name") and item.get("name"):
                        item["group_name"] = item["name"]
                    if not item.get("group_code") and item.get("code"):
                        item["group_code"] = item["code"]
                    if "segments" not in item:
                        item["segments"] = []

                    segments = item.get("segments", [])
                    segment_number = segments[0] if len(segments) > 0 else None
                    group_code = item.get("group_code")

                    existing_group = await self._wares_group_repository.get_by_segment_or_groupcode(
                        segment_number=segment_number,
                        group_code=group_code,
                    )
                    if existing_group:
                        item["paymentDeferment"] = existing_group.deferral

            self.logger.info(f"Получено {len(data)} групп товаров")
            return data

        except Exception as e:
            self.logger.error(f"Ошибка при получении групп товаров: {str(e)}")
            raise RegistrationException(f"Ошибка при получении групп товаров: {str(e)}")

    async def get_bank_info(self, bic: str = None, inn: str = None) -> Dict[str, Any]:
        """Получение информации о банке из DaData API с использованием асинхронного клиента"""
        try:
            self.logger.debug(f"Запуск async запроса банка для BIC: {bic}, INN: {inn}")
            suggestions = await asyncio.wait_for(self._dadata.find_bank(bic=bic, inn=inn), timeout=12.0)
            return suggestions[0] if suggestions else None

        except asyncio.TimeoutError:
            self.logger.error(f"Таймаут DaData bank API для BIC: {bic}, INN: {inn}")
            raise RegistrationException("Превышено время ожидания при получении информации о банке")
        except Exception as e:
            self.logger.error(f"Ошибка DaData bank API для BIC: {bic}, INN: {inn}, ошибка: {str(e)}")
            raise RegistrationException(f"Ошибка при получении информации о банке: {str(e)}")

    async def check_supplier_exists(self, inn: str = None, email: str = None, phone: str = None) -> Dict[str, bool]:
        """Проверка существования поставщика с использованием сервиса корпоративного портала."""
        try:
            self.logger.info(
                f"Проверка существования поставщика через корпоративный портал: INN={inn}, email={email}, phone={phone}"
            )
            result = await self._corportal.check_supplier_exists(inn=inn, email=email, phone=phone)

            # Приведение ответа к ожидаемому формату API
            if isinstance(result, dict):
                return result
            else:
                return json.loads(result)
        except Exception as e:
            self.logger.error(f"Ошибка при проверке существования поставщика: {str(e)}")
            raise RegistrationException(f"Ошибка при проверке существования поставщика: {str(e)}")

    async def get_legitimacy_list(self) -> List[Dict[str, Any]]:
        """Получить список активных элементов легитимности, отсортированных по приоритету."""
        try:
            legitimacy_items = await engine.find(Legitimacy, Legitimacy.enabled == True)  # noqa
            # Сортируем вручную, так как сортировка ODM может работать нестабильно
            sorted_items = sorted(legitimacy_items, key=lambda x: x.priority)

            return [
                {
                    "id": str(item.id),
                    "name": item.name,
                    "html": item.innerHTML,
                    "priority": item.priority,
                }
                for item in sorted_items
            ]
        except Exception as e:
            raise RegistrationException(f"Ошибка при получении списка легитимности: {str(e)}")

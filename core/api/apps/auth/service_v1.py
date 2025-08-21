import abc
import dataclasses
import json
from datetime import datetime
from typing import List

from phonenumbers import NumberParseException
from starlette import status
from starlette.background import BackgroundTasks
from starlette.exceptions import HTTPException

from core.api.apps.auth.exceptions import (
    AuthException,
    CheckFormException,
    CheckSupplierException,
    FormSupplierException,
    RegistrationSupplierException,
    WaresGroupsException,
)
from core.api.apps.auth.models import Phone, User
from core.api.apps.auth.schemas.body import AuthBySmsBody, AuthLoginBody, ConfirmSmsBody, LegitimacyBody
from core.api.apps.auth.schemas.data import AuthBySmsData, AuthUserData, ProfileData, SmsResultData, TokenData
from core.api.apps.user_managers.user_services_managers import UserServiceManager
from core.base.schemas.responses import ErrorResponseData
from core.containers import containers
from core.srv.api.sms import get_info_sms
from core.srv.config import FAILED_LOGINS_COUNT, FAILED_LOGINS_EXPIRES_IN, LKP_1C_URL, LKP_CORPORTAL_URL
from core.srv.db.mongodb import engine
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.func.func import get_user_from_login
from core.srv.func.http_client import AsyncBaseApi
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult
from core.srv.services.security.exceptions.login import SecurityExceedingLimitLoginException
from core.srv.services.security.schemas.token import SecurityTokenData
from core.srv.services.security.services.user_security import UserSecurityService


@dataclasses.dataclass
class AbstractAuth(abc.ABC):
    _user_repository: UserMongoRepository
    _user_security_service: UserSecurityService
    _client1C: AbstractClient1c

    @abc.abstractmethod
    async def get_user_segments(self, user_id: str = None) -> List[str]:
        """Метод для получения сегментам из 1С"""

    @abc.abstractmethod
    async def user_get_services(self, user: User = None) -> List[str]:
        """Метод для получения сервисов"""

    @abc.abstractmethod
    async def login(self, body: AuthLoginBody, client_host: str = None) -> TokenData:
        """Метод для авторизации"""

    @abc.abstractmethod
    async def login_virtual(self, login: str) -> TokenData:
        """Автоматическая авторизация без ввода пароля"""

    @abc.abstractmethod
    async def confirm_sms(self, body: ConfirmSmsBody) -> TokenData:
        """Метод для авторизации по коду с телефона"""

    @abc.abstractmethod
    async def check_form(self, login: str, token: str) -> TokenData:
        """Метод для проверки пользователя по логину"""

    @abc.abstractmethod
    async def send_sms(self, body: AuthBySmsBody, background_tasks: BackgroundTasks) -> AuthBySmsData:
        """Метод для отправки смс"""

    @abc.abstractmethod
    async def sms_sended_result(self, login: str, phone: str) -> SmsResultData:
        """Метод для проверки отправки смс"""

    @abc.abstractmethod
    async def logout(self, user: User) -> bool:
        """Метод для разлогинивания"""

    @abc.abstractmethod
    async def me(self, user: User, token: str) -> ProfileData:
        """Метод для обновления инфы по пользователю"""

    @abc.abstractmethod
    async def send_legitimacy(self, body: LegitimacyBody, db_user: User) -> bool:
        """Метод для подтверждения легитимности"""

    @abc.abstractmethod
    async def health_check(self, user: User) -> dict:
        """Метод для проверки работоспособности системы"""

    @abc.abstractmethod
    async def check_portal(self) -> None:
        """Метод для проверки доступности Bitrix портала"""


class AuthService(AbstractAuth):

    # def __init__(self, client1c_container):
    #     self.__client1C = client1c_container.service()

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception("при получении данных произошла ошибка")

        if not isinstance(content, dict) and content.status_code >= 400:
            raise AuthException(*json.loads(content.body).get("messages"))

        if content.get("error"):
            raise AuthException(*content.get("messages"))

    @staticmethod
    def _validate_services(self, content):
        self._validate(content)
        if content.get("resultCode") == 1:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=content["messages"])

    @staticmethod
    def _validate_user(db_user):
        if not db_user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Пользователь не найден")

    @staticmethod
    async def _validate_login(login, password, db_user, client_host):
        try:
            if not db_user or not await containers["security"].login_service().verify_password(
                client_host, login, password, db_user.hashed_password
            ):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Неверный логин или пароль")
        except SecurityExceedingLimitLoginException:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Вы ввели неверный пароль {FAILED_LOGINS_COUNT} раз(а)."
                f" Пожалуйста, попробуйте через "
                f"{int(FAILED_LOGINS_EXPIRES_IN / 60)} минут.",
            )

    async def get_user_segments(self, user_id=None):
        url = f"{LKP_1C_URL}core/user/segments/{user_id}"
        content = await self._client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def user_get_services(self, user=None) -> List[str]:
        await user.check_need_chk_legitimacy()
        services = []
        if user.need_chk_legitimacy is False:
            url = f"{LKP_1C_URL}core/services/{user.UUID}"
            content = await self._client1C.get(url, MethodResult.Data)
            self._validate_services(self, content)
            services = content.get("data")
        return services

    @staticmethod
    def _supplier_url(user: User):
        return f"{LKP_1C_URL}core/user/suppliers/{user.UUID}"

    async def _login(self, user: User) -> SecurityTokenData:
        if user.UUID:
            services = await self.user_get_services(user)
            user_service_manager = UserServiceManager(user=user, new_services=services)
            await user_service_manager.get_started_with_services()

            content = await self._client1C.get(self._supplier_url(user), MethodResult.Data)
            self._validate(content)
            suppliers = content
            if suppliers.get("error") == 1:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=suppliers.get("messages"))

            user.suppliers = suppliers.get("data").get("suppliers")
            if not (user.current_supplier and user.current_supplier in user.suppliers):
                user.current_supplier = suppliers.get("data").get("currentSupplier")

        token_data = self._user_security_service.create_token_data_by_user(user=user)

        await self._user_repository.save_user(user=user)

        return token_data

    async def login(self, body: AuthLoginBody, client_host=None) -> tuple[dict, User]:
        db_user = await get_user_from_login(body.login)
        await self._validate_login(body.login, body.password, db_user, client_host)
        user_data = await self._login(db_user)
        data = TokenData.from_security_service_token_data(token_data=user_data)

        return data, db_user

    async def login_virtual(self, login: str):
        db_user = await get_user_from_login(login)

        user_data = await self._login(db_user)
        return TokenData.from_security_service_token_data(token_data=user_data)

    async def confirm_sms(self, body: ConfirmSmsBody):
        db_user = await self._user_repository.get_user_by_login(login=body.login)
        self._validate_user(db_user)
        try:
            await db_user.check_authorization_code(body.code)
            phone = Phone(body.phone)
            phone.is_valid_number()
        except HTTPException as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.detail)
        except NumberParseException:
            return ErrorResponseData(
                messages=["Введенные данные не похожи на номер телефона. " "Проверьте правильность введенных данных."]
            )
        db_user.phone = phone.number
        db_user.code = None
        await engine.save(db_user)
        await self._user_repository.save_user(user=db_user)

        user_data = await self._login(db_user)
        data = TokenData.from_security_service_token_data(token_data=user_data)

        return data

    async def check_form(self, login, token):
        db_user = await self._user_repository.get_user_by_login(login=login)
        self._validate_user(db_user)
        data = ProfileData.create_from_user(user=db_user, token=token)
        return data

    async def send_sms(self, body: AuthBySmsBody, background_tasks: BackgroundTasks):
        phone = Phone(body.phone)
        db_user = await self._user_repository.get_user_by_login(login=body.login)
        self._validate_user(db_user)
        phone.is_valid_number()
        await db_user.send_code(background_tasks, phone.number)
        data = AuthUserData.create_from_user(user=db_user)

        return data

    async def sms_sended_result(self, login=None, phone=None):
        db_user = await self._user_repository.get_user_by_login(login=login)
        self._validate_user(db_user)
        info_sms = await get_info_sms(phone=phone, code=db_user.code)
        if info_sms:
            await engine.delete(info_sms)
            # if not info_sms.sended:
            #     raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=info_sms.text)
            # else:
            return SmsResultData(phone=phone, sended=info_sms.sended, text=info_sms.text)
        else:
            return SmsResultData(phone=phone, sended=False, text="Не удалось отправить сообщение")

    async def logout(self, user=None):
        self._validate_user(user)

        return True

    async def me(self, user, token) -> ProfileData:
        self._validate_user(user)
        user.services = await self.user_get_services(user)
        await self._user_repository.save_user(user)

        data = ProfileData.create_from_user(user=user, token=token)
        data.lkp_1c_url = LKP_1C_URL

        if data.type == "outsourcing":
            data.need_chk_legitimacy = False
            data.questionnaire_can_edit = False
            data.questionnaire_required = False

        return data

    async def send_legitimacy(self, body: LegitimacyBody, db_user=None):
        dt = datetime.now()
        arr = []
        for i in body.legitimacy:
            arr.append({"id": i, "datetime": dt})
        db_user.chk_legitimacy = db_user.chk_legitimacy + arr
        db_user.services = await self.user_get_services(db_user)
        user_service_manager = UserServiceManager(user=db_user, new_services=db_user.services)
        await user_service_manager.get_started_with_services()
        await engine.save(db_user)

        return True

    async def health_check(self, user: User) -> dict:
        """Проверка работоспособности внешних сервисов 1C"""
        services_url = f"{LKP_1C_URL}core/services/{user.UUID}"
        cities_url = f"{LKP_1C_URL}core/cities"

        services_status = "ok"
        cities_status = "ok"

        if not (user.UUID is None or user.UUID == ""):
            try:
                # Проверяем доступность сервиса services
                services_response = await self._client1C.get(services_url, MethodResult.Data)
                if not services_response or services_response.get("error"):
                    services_status = "error"
            except Exception:
                services_status = "error"

        try:
            # Проверяем доступность сервиса cities
            cities_response = await self._client1C.get(cities_url, MethodResult.Data)
            if not cities_response or cities_response.get("error"):
                cities_status = "error"
        except Exception:
            cities_status = "error"

        overall_status = "ok" if (services_status == "ok" and cities_status == "ok") else "error"

        return {
            "services_status": services_status,
            "cities_status": cities_status,
            "overall_status": overall_status,
        }

    async def check_portal(self) -> None:
        """Проверка доступности Bitrix портала эндпоинтов"""
        http_client = AsyncBaseApi()

        # Проверка waresGroups.php
        try:
            url = f"{LKP_CORPORTAL_URL}api/lkp/waresGroups.php"
            response = await http_client.get(url)
            if not (response and response.get("status_code") == 200):
                raise WaresGroupsException(f'Портал Битрикс недоступен. Ошибка запроса "{url}"')
        except WaresGroupsException:
            raise
        except Exception:
            url = f"{LKP_CORPORTAL_URL}api/lkp/waresGroups.php"
            raise WaresGroupsException(f'Портал Битрикс недоступен. Ошибка запроса "{url}"')

        # Проверка registrationSupplier.php
        try:
            url = f"{LKP_CORPORTAL_URL}api/lkp/registrationSupplier.php"
            response = await http_client.get(url)
            if not (response and response.get("status_code") == 200):
                raise RegistrationSupplierException(f'Портал Битрикс недоступен. Ошибка запроса "{url}"')
        except RegistrationSupplierException:
            raise
        except Exception:
            url = f"{LKP_CORPORTAL_URL}api/lkp/registrationSupplier.php"
            raise RegistrationSupplierException(f'Портал Битрикс недоступен. Ошибка запроса "{url}"')

        # Проверка formSupplier.php
        try:
            url = f"{LKP_CORPORTAL_URL}api/lkp/formSupplier.php"
            response = await http_client.get(url)
            if not (response and response.get("status_code") == 200):
                raise FormSupplierException(f'Портал Битрикс недоступен. Ошибка запроса "{url}"')
        except FormSupplierException:
            raise
        except Exception:
            url = f"{LKP_CORPORTAL_URL}api/lkp/formSupplier.php"
            raise FormSupplierException(f'Портал Битрикс недоступен. Ошибка запроса "{url}"')

        # Проверка checkSupplier.php
        try:
            url = f"{LKP_CORPORTAL_URL}api/lkp/checkSupplier.php"
            response = await http_client.get(url)
            if not (response and response.get("status_code") == 200):
                raise CheckSupplierException(f'Портал Битрикс недоступен. Ошибка запроса "{url}"')
        except CheckSupplierException:
            raise
        except Exception:
            url = f"{LKP_CORPORTAL_URL}api/lkp/checkSupplier.php"
            raise CheckSupplierException(f'Портал Битрикс недоступен. Ошибка запроса "{url}"')

        # Проверка checkForm.php
        try:
            url = f"{LKP_CORPORTAL_URL}api/lkp/checkForm.php"
            response = await http_client.get(url)
            if not (response and response.get("status_code") == 200):
                raise CheckFormException(f'Портал Битрикс недоступен. Ошибка запроса "{url}"')
        except CheckFormException:
            raise
        except Exception:
            url = f"{LKP_CORPORTAL_URL}api/lkp/checkForm.php"
            raise CheckFormException(f'Портал Битрикс недоступен. Ошибка запроса "{url}"')

import abc
import json
from datetime import datetime
from typing import List

from phonenumbers import NumberParseException
from starlette import status
from starlette.background import BackgroundTasks
from starlette.exceptions import HTTPException

from core.base.schemas.responses import ErrorResponseData
from core.containers import containers
from core.srv.api.sms import get_info_sms
from core.api.apps.auth.exceptions import AuthException
from core.api.apps.auth.models import User, Phone
from core.api.apps.auth.schemas.body import AuthLoginBody, ConfirmSmsBody, AuthBySmsBody, LegitimacyBody
from core.api.apps.auth.schemas.data import TokenData, ProfileData, AuthBySmsData, AuthUserData, SmsResultData
from core.api.apps.user_managers.user_services_managers import UserServiceManager
from core.srv.config import LKP_1C_URL, FAILED_LOGINS_COUNT, FAILED_LOGINS_EXPIRES_IN
from core.srv.db.mongodb import engine
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.func.func import get_user_from_login
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult
from core.srv.services.security.exceptions.login import SecurityExceedingLimitLoginException

from core.srv.services.security.services.user_security import UserSecurityService


class AbstractAuth(abc.ABC):
    _user_repository: UserMongoRepository
    _user_security_service: UserSecurityService
    __client1C: AbstractClient1c

    @abc.abstractmethod
    async def get_user_segments(self, user_id: str = None) -> List[str]:
        """Метод для получения сегментам из 1С """

    @abc.abstractmethod
    async def user_get_services(self, user: User = None) -> List[str]:
        """Метод для получения сервисов """

    @abc.abstractmethod
    async def authorizate(self, user: User) -> User:
        """Метод для заполнения сервисов и поставщиков """

    @abc.abstractmethod
    async def login(self, body: AuthLoginBody, client_host: str = None) -> TokenData:
        """Метод для авторизации"""

    @abc.abstractmethod
    async def confirm_sms(self, body: ConfirmSmsBody) -> TokenData:
        """Метод для авторизации по коду с телефона"""

    @abc.abstractmethod
    async def check_form(self, login: str) -> TokenData:
        """Метод для проверки пользователя по логину"""

    @abc.abstractmethod
    async def send_sms(self, body: AuthBySmsBody, background_tasks: BackgroundTasks) -> AuthBySmsData:
        """Метод для отправки смс"""

    @abc.abstractmethod
    async def sms_sended_result(self, login: str, phone: str) -> SmsResultData:
        """Метод для проверки отправки смс"""

    @abc.abstractmethod
    async def logout(self, db_user: User) -> bool:
        """Метод для разлогинивания"""

    @abc.abstractmethod
    async def refresh_token(self, refresh_token: str) -> TokenData:
        """Метод для Получение новой пары токенов через refresh token"""

    @abc.abstractmethod
    async def me(self, db_user: User) -> ProfileData:
        """Метод для обновления инфы по пользователю"""

    @abc.abstractmethod
    async def send_legitimacy(self, body: LegitimacyBody, db_user: User) -> bool:
        """Метод для подтверждения легитимности"""


class AuthService(AbstractAuth):

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception(f'при получении данных произошла ошибка')

        if not isinstance(content, dict) and content.status_code >= 400:
            raise AuthException(*json.loads(content.body).get('messages'))

        if content.get('error'):
            raise AuthException(*content.get('messages'))

    @staticmethod
    def _validate_services(self, content):
        self._validate(content)
        if content.get('resultCode') == 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=content['messages']
            )

    @staticmethod
    def _validate_user(db_user):
        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Пользователь не найден"
            )

    @staticmethod
    async def _validate_login(login, password, db_user, client_host):
        try:
            if not db_user or not await containers['security'].login_service().verify_password(
                    client_host,
                    login,
                    password,
                    db_user.hashed_password):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="Неверный логин или пароль"
                )
        except SecurityExceedingLimitLoginException:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=f'Вы ввели неверный пароль {FAILED_LOGINS_COUNT} раз(а).'
                                                                f' Пожалуйста, попробуйте через '
                                                                f'{int(FAILED_LOGINS_EXPIRES_IN / 60)} минут.'
            )

    async def get_user_segments(self, user_id=None):
        url = f'{LKP_1C_URL}core/user/segments/{user_id}'
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')

    async def user_get_services(self, user=None) -> List[str]:
        await user.check_need_chk_legitimacy()
        services = []
        if user.need_chk_legitimacy is False:
            url = f'{LKP_1C_URL}core/services/{user.UUID}'
            content = await self.__client1C.get(url, MethodResult.Data)
            self._validate_services(self, content)
            services = content.get('data')
        return services

    async def authorizate(self, user: User) -> User:
        if not user.UUID:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Неверные настройки пользователя. Обратитесь, "
                                                                "пожалуйста, в техподдержку Самбери "
            )
        services = await self.user_get_services(user)
        user_service_manager = UserServiceManager(user=user, new_services=services)
        await user_service_manager.get_started_with_services()
        url = f'{LKP_1C_URL}core/user/suppliers/{user.UUID}'
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        suppliers = content
        if suppliers.get('error') == 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=suppliers.get('messages')
            )

        user.suppliers = suppliers.get('data').get('suppliers')
        user.current_supplier = suppliers.get('data').get('currentSupplier')
        token_data = self._user_security_service.create_token_data_by_user(user=user)
        user.access_token = token_data.access_token
        user.refresh_token = token_data.refresh_token

        await self._user_repository.save_user(user=user)

        return user

    async def login(self, body: AuthLoginBody, client_host=None):
        db_user = await get_user_from_login(body.login)
        await self._validate_login(body.login, body.password, db_user, client_host)
        user_data = await self.authorizate(db_user)
        data = TokenData.create_from_user(user=user_data)
        return data

    async def confirm_sms(self, body: ConfirmSmsBody):
        db_user = await self._user_repository.get_user_by_login(login=body.login)
        self._validate_user(db_user)
        try:
            await db_user.check_authorization_code(body.code)
            phone = Phone(body.phone)
            phone.is_valid_number()
        except HTTPException as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.detail)
        except NumberParseException as e:
            return ErrorResponseData(messages=["Введенные данные не похожи на номер телефона. "
                                               "Проверьте правильность введенных данных."])
        db_user.phone = phone.number
        db_user.code = None
        await engine.save(db_user)
        await self._user_repository.save_user(user=db_user)

        user_data = await self.authorizate(db_user)
        data = TokenData.create_from_user(user=user_data)
        return data

    async def check_form(self, login=None):
        db_user = await self._user_repository.get_user_by_login(login=login)
        self._validate_user(db_user)
        data = ProfileData.create_from_user(user=db_user)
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
            return info_sms
        else:
            return SmsResultData()

    async def logout(self, db_user=None):
        self._validate_user(db_user)
        db_user.access_token = None
        db_user.refresh_token = None
        await engine.save(db_user)
        return True

    async def refresh_token(self, refresh_token=None):
        if not refresh_token:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Не передан токен")
        decode_token(refresh_token)
        user = await engine.find_one(User, User.refresh_token == refresh_token)
        if user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="unauthorized user")
        user.access_token = create_access_token(data={"username": user.login})
        user.refresh_token = create_refresh_token(data={"username": user.login})
        await engine.save(user)
        data = TokenData.create_from_user(user=user)
        return data

    async def me(self, db_user=None):
        self._validate_user(db_user)
        db_user.services = await self.user_get_services(db_user)
        await engine.save(db_user)
        data = ProfileData.create_from_user(user=db_user)
        return data

    async def send_legitimacy(self, body: LegitimacyBody, db_user=None):
        dt = datetime.now()
        arr = []
        for i in body.legitimacy:
            arr.append({'id': i, 'datetime': dt})
        db_user.chk_legitimacy = db_user.chk_legitimacy + arr
        db_user.services = await self.user_get_services(db_user)
        user_service_manager = UserServiceManager(user=db_user, new_services=db_user.services)
        await user_service_manager.get_started_with_services()
        await engine.save(db_user)
        return True



import dataclasses

from loguru import logger
from tzlocal import get_localzone

from core.api.apps.auth.v1.models import User
from core.srv.api.processing_new.apps.processing import ProcessingApps
from core.srv.db.repositories.sms import SmsMongoRepository
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.services.core.services import BaseService
from core.srv.services.loggers import services_pipeline_logger
from core.srv.services.users.exceptions import BaseUserException
from core.srv.services.users.schemas.user_info import UserInfoData, SendedSmsInfo


@dataclasses.dataclass
class UserInfoService(BaseService):
    """
    Сервис для получения данных о пользователе
    """
    _user_repository: UserMongoRepository
    _SmsMongoRepository: SmsMongoRepository

    async def _sms_info(self, user: User) -> SendedSmsInfo:
        sended_sms = await self._SmsMongoRepository.sended_sms(user)
        sms_info = SendedSmsInfo()
        sms_info.amount = len(sended_sms)
        last_sms = sended_sms[0] if sms_info.amount > 0 else None
        sms_info.last_date = last_sms['date'].replace(microsecond=0) if last_sms is not None else None
        sms_info.last_success = last_sms['sended'] if last_sms is not None else None
        sms_info.last_message = last_sms['text'] if last_sms is not None else None
        sms_info.sended_sms = sended_sms

        return sms_info

    async def _get_user_info(self, user: User) -> UserInfoData:
        user_info: UserInfoData = UserInfoData.parse_obj(user)
        user_info.date_creation = user.id.generation_time.astimezone(get_localzone()).replace(tzinfo=None)

        try:
            person_info = await ProcessingApps.get_user_app().person_service.get_person_info(user=user)
            user_info.date_registration = person_info.registrationDate.astimezone(get_localzone()).replace(tzinfo=None)
            user_info.balance = f'{person_info.balance.amount} {person_info.balance.currency}'
        except Exception:
            user_info.date_registration = None
            user_info.balance = '0 бнс.'

        user_info.sms_info = await self._sms_info(user)

        return user_info

    @logger.catch(exclude=BaseUserException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def full_info(self, user: User) -> UserInfoData:
        """Подробная информация о пользователе"""
        return await self._get_user_info(user)

    @logger.catch(exclude=BaseUserException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def full_info_by_id(self, id: str) -> UserInfoData:
        """Подробная информация о пользователе"""
        user = await self._user_repository.get_user_by_id(id)
        return await self._get_user_info(user)


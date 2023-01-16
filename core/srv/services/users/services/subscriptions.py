import dataclasses
from typing import Optional

from loguru import logger

from core.api.apps.auth.v1.models import User
from core.base.models.loyality import AllowCheck
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.services.core.services import BaseService
from core.srv.services.loggers import services_pipeline_logger
from core.srv.services.users.exceptions import BaseUserException, \
    ChangeUserSubscriptionsException


@dataclasses.dataclass
class UserSubscriptionsService(BaseService):
    """
    Сервис для работы с подписками пользователя (участником программы лояльности)
    """

    _user_repository: UserMongoRepository

    @logger.catch(exclude=BaseUserException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def change_user_subscriptions(
            self,
            user: User,
            allow_sms: Optional[bool] = None,
            allow_push: Optional[bool] = None,
            allow_email: Optional[bool] = None,
            allow_check: Optional[AllowCheck] = None,
            unsubscription_comment: Optional[str] = None
    ) -> None:
        """
        Изменить подписки пользователя

        :raises ChangeUserSubscriptionsException: если не удалось изменить подписки пользователя
        """
        try:
            await user.set_confirms(allow_sms, allow_push, allow_email, allow_check)
        except Exception as e:
            raise ChangeUserSubscriptionsException("Не удалось изменить подписки пользователя")

        if unsubscription_comment is not None:
            await self._user_repository.update_user(user.id,
                                                    unsubscribe_comment=unsubscription_comment)

    @logger.catch(exclude=BaseUserException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def change_user_subscriptions_by_email(
            self,
            user_email: str,
            allow_sms: Optional[bool] = None,
            allow_push: Optional[bool] = None,
            allow_email: Optional[bool] = None,
            allow_check: Optional[AllowCheck] = None,
            unsubscription_comment: Optional[str] = None
    ) -> None:
        """
        Изменить подписки пользователя со следующим email'ом

        :raises ChangeUserSubscriptionsException: если не удалось изменить подписки пользователя
        """
        user = await self._user_repository.get_user_by_email(user_email)
        if user is None:
            raise ChangeUserSubscriptionsException("Не удалось отменить подписку, т.к. "
                                                   "пользователь с указанным email не найден")

        await self.change_user_subscriptions(user, allow_sms, allow_push, allow_email, allow_check,
                                             unsubscription_comment)

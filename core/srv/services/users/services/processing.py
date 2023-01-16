import dataclasses

from fastapi import HTTPException
from loguru import logger

from core.api.apps.auth.v1.models import User
from core.base.schemas.loymax.publicapi.v1_2.loymax import ResultModelOfUserInfoResult
from core.srv.api.processing_new.apps.processing import ProcessingApps
from core.srv.api.processing_new.apps.subscriptions.schemas import UnsubscriptionSchema
from core.srv.api.processing_new.apps.subscriptions.services import UnsubscriptionLoymaxService
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.services.core.services import BaseService
from core.srv.services.loggers import services_pipeline_logger
from core.srv.services.users.exceptions import BaseUserException, UserProcessingException, \
    UserProcessingRejectSubException


@dataclasses.dataclass
class UserProcService(BaseService):
    """
    Сервис для работы с процессингом под пользователем (участником программы лояльности)
    """

    _user_repository: UserMongoRepository

    # _processing_user_service_factory: Factory[UserProcessingService]

    @logger.catch(exclude=BaseUserException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def update_user_processing_id(self, user: User, *, commit: bool = True) -> None:
        """
        Обновить в пользователе processing_id

        :param user: пользователь
        :param commit: сохранить изменения в БД
        :return:
        :raises UserProcessingException: если произошла ошибка при получении данных пользователя из процессинга
        """

        try:
            user_info = await ProcessingApps.get_user_app().service.get_user_info(user=user)
        except Exception as e:
            raise UserProcessingException from e

        user.processing_id = user_info.id

        if commit:
            await self._user_repository.save_user(user=user)


@dataclasses.dataclass
class MailingListService(BaseService):
    """
    Сервис для работы с рассылками участника лояльности
    """

    _user_repository: UserMongoRepository
    _loymax: UnsubscriptionLoymaxService
    _user: User = None
    _loymax_res_data: ResultModelOfUserInfoResult = None

    def _check_existence_user(self):
        if self._user is None:
            raise UserProcessingRejectSubException('Произошла ошибка при отмене подписки в лоймаксе')

    def _check_loymax_answer(self):
        if not self._loymax_res_data:
            raise UserProcessingRejectSubException('Произошла ошибка при отмене подписки в лоймаксе')

    @logger.catch(exclude=BaseUserException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def cancel_subscriptions(self, email: str, cancel_subscriptions_body: UnsubscriptionSchema) -> User:
        """
        Произвести обработку отмены клиентом рассылки

        :param email Электронная почта
        :param cancel_subscriptions_body Описание причины отмены
        """

        try:
            self._loymax_res_data = await self._loymax.cancel_subscriptions_in_loymax()
            self._check_loymax_answer()
            self._user = await self._user_repository.get_user_by_email(email)
            self._check_existence_user()
            await self._user_repository.update_user(self._user.id,
                                                    unsubscribe_comment=cancel_subscriptions_body.comment)

        except UserProcessingRejectSubException as e:
            raise HTTPException(status_code=400,
                                detail=str(e))

        return self._user

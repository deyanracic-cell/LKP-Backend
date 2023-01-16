import dataclasses

from loguru import logger
from starlette.background import BackgroundTasks

from core.api.apps.auth.v1.models import User
from core.srv.api.processing_new.apps.call_center.services import CallCenterProcessingService
from core.srv.apps.payments.repositories.carts import CartProductsMongoRepository
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.services.core.services import BaseService
from core.srv.services.loggers import services_pipeline_logger
from core.srv.services.users.exceptions import UserDeregistrationCodeVerificationException, BaseUserException, \
    UserDeregistrationProcessingException
from core.srv.services.users.services.processing import UserProcService
from core.srv.services.users.services.user import UserService


@dataclasses.dataclass
class UserDeregistrationService(BaseService):
    """
    Сервис для исключения пользователя из программы лояльности (ПЛ)
    """

    _user_repository: UserMongoRepository
    _cart_repository: CartProductsMongoRepository

    _user_service: UserService
    _user_processing_service: UserProcService
    _processing_call_center_service: CallCenterProcessingService

    @logger.catch(exclude=BaseUserException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def get_user_deregistration_code(self, user: User, background_tasks: BackgroundTasks, send: bool) -> str:
        """
        Получить код для подтверждения исключения из программы лояльности (ПЛ)

        :param user: пользователь
        :param background_tasks:
        :return: код подтверждения
        """

        await user.send_code(background_tasks=background_tasks, send=send)
        code = user.code

        return code

    def _deregistration_code_validation(self, user: User, code: str):
        if not (code and user.code == code):
            with self.app_logger.contextualize(dict(user_id=user.id)) as cl:
                msg_err = f"Код не прошел проверку для исключения пользователя из ПЛ"
                cl.logger.error(msg_err)
                raise UserDeregistrationCodeVerificationException(msg_err)

    @logger.catch(exclude=BaseUserException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def deregistrate_user_by_code(self, user: User, code: str, reason: str):
        """
        Исключить пользователя из программы лояльности (ПЛ)

        :param user: пользователь
        :param code: код подтверждения
        :param reason: причина исключения из ПЛ
        :raises UserDeregistrationCodeVerificationException: если код в пользователе не совпадает с переданным
            для проверки кодом
            или если не передан код для проверки
        :raises UserDeregistrationProcessingException: если проиозошла ошибка в процессинге
            при исключении пользователя из ПЛ
        :raises UserProcessingException: если произошла ошибка при обновлении processing_id в пользователе
            данными из процессинга
        """

        self._deregistration_code_validation(user=user, code=code)

        # если пользователь прошел регистрацию полностью, но у него нет processing_id,
        # то получаем его из процессинга и сохраняем в пользователя
        if self._user_service.is_user_register_completed(user=user) and \
                not self._user_service.is_processing_user(user=user):
            await self._user_processing_service.update_user_processing_id(user=user)

        if self._user_service.is_processing_user(user=user):
            try:
                await self._processing_call_center_service.deregister_person(user=user, reason=reason)
            except Exception as e:
                raise UserDeregistrationProcessingException("При исключении пользователя из ПЛ "
                                                            "в процессинге произошла ошибка") from e

        await self._cart_repository.remove_cart_by_user(user=user)
        await self._user_repository.delete_user(user=user)


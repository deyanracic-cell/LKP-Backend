import abc
import datetime
import json

from typing import Optional, List
from core.srv.apps.promo.exceptions import PromoException
from core.srv.apps.promo.schemas.body import PromoProposalApproval, PromoProposalChange, PromoProposalCreate
from core.srv.apps.promo.schemas.responses import CellsAvailableSuccessResponseData, CitiesSuccessResponseData, \
    PromoProposalSuccessResponseData, PromoAgreementSuccessResponseData, PromoProposalApprovalSuccessResponseData, \
    PromoProposalCreateSuccessResponseData
from core.srv.config import LKP_1C_URL
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


class AbstractPromo(abc.ABC):
    __client1C: AbstractClient1c

    @abc.abstractmethod
    async def get_cells_available(self, supplier_id: str = None,
                                  date_to: Optional[str] = None) -> CellsAvailableSuccessResponseData:
        """Метод для получения настройки промо и доступные ячейки за месяц периода"""

    @abc.abstractmethod
    async def get_cities(self) -> CitiesSuccessResponseData:
        """Метод для получения города (группы магазинов)"""

    @abc.abstractmethod
    async def get_promo_proposal(self, proposal_id: str = None) -> PromoProposalSuccessResponseData:
        """Метод для получения статус заявки"""

    @abc.abstractmethod
    async def get_promo_agreement(self, proposal_id: str = None) -> PromoAgreementSuccessResponseData:
        """Метод для получения статус заявки"""

    @abc.abstractmethod
    async def promo_proposal_approval(self, body: PromoProposalApproval,
                                      user_id: str = None) -> PromoProposalApprovalSuccessResponseData:
        """Метод для отправления на согласование"""

    @abc.abstractmethod
    async def promo_proposal_create(self, body: PromoProposalCreate,
                                    user_id: str = None) -> PromoProposalCreateSuccessResponseData:
        """Метод для создания предложения на промо"""

    @abc.abstractmethod
    async def promo_proposal_change(self, body: PromoProposalChange, user_id: str = None) -> bool:
        """Метод для Редактирование предложения на промо"""


class PromoService(AbstractPromo):

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception(f'при получении данных произошла ошибка')

        if not isinstance(content, dict) and content.status_code == 400:
            raise PromoException(*json.loads(content.body).get('messages'))

        if content.get('error'):
            raise PromoException(*content.get('messages'))

    async def get_cells_available(self, supplier_id=None, date_to=None):
        url = f'{LKP_1C_URL}cells/available/{supplier_id}/{date_to}/'
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')

    async def get_cities(self):
        url = f'{LKP_1C_URL}cities/'
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')

    async def get_promo_proposal(self, proposal_id=None):
        url = f'{LKP_1C_URL}promo/proposal/status/{proposal_id}/'
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')

    async def get_promo_agreement(self, proposal_id=None):
        url = f'{LKP_1C_URL}promo/agreement/{proposal_id}/'
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')

    async def promo_proposal_approval(self, body: PromoProposalApproval, user_id=None):
        url = f'{LKP_1C_URL}promo/proposal/send_for_approval/{user_id}'
        content = await self.__client1C.post(url, body.json())
        self._validate(content)
        return content.get('data')

    async def promo_proposal_create(self, body: PromoProposalCreate, user_id=None):
        url = f'{LKP_1C_URL}promo/proposal/creating/{user_id}'
        content = await self.__client1C.post(url, body.json())
        self._validate(content)
        return content.get('data')

    async def promo_proposal_change(self, body: PromoProposalChange, user_id=None):
        url = f'{LKP_1C_URL}promo/proposal/editing/{user_id}'
        content = await self.__client1C.post(url, body.json())
        self._validate(content)
        return True

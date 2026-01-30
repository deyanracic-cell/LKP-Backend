import abc
import json
from typing import List, Optional

from core.api.apps.promo.exceptions import PromoException
from core.api.apps.promo.schemas.body import PromoProposalApproval, PromoProposalChange, PromoProposalCreate
from core.api.apps.promo.schemas.data import (
    CellsAvailableData,
    CitiesData,
    PromoAgreementData,
    PromoProposalApprovalData,
    PromoProposalCreateData,
    PromoProposalData,
)
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client1c_lkp_api.promo import Client1cPromoService


class AbstractPromo(abc.ABC):
    _promo_client: Client1cPromoService

    @abc.abstractmethod
    async def get_cells_available(
        self, supplier_id: str = None, date_to: Optional[str] = None
    ) -> List[CellsAvailableData]:
        """Метод для получения настройки промо и доступные ячейки за месяц периода"""

    @abc.abstractmethod
    async def get_cities(self) -> List[CitiesData]:
        """Метод для получения города (группы магазинов)"""

    @abc.abstractmethod
    async def get_promo_proposal(self, proposal_id: str = None) -> List[PromoProposalData]:
        """Метод для получения статус заявки"""

    @abc.abstractmethod
    async def get_promo_agreement(self, proposal_id: str = None) -> List[PromoAgreementData]:
        """Метод для получения документа промосоглашения"""

    @abc.abstractmethod
    async def promo_proposal_approval(
        self, body: PromoProposalApproval, user_id: str = None
    ) -> List[PromoProposalApprovalData]:
        """Метод для отправления на согласование"""

    @abc.abstractmethod
    async def promo_proposal_create(self, body: PromoProposalCreate, user_id: str = None) -> PromoProposalCreateData:
        """Метод для создания предложения на промо"""

    @abc.abstractmethod
    async def promo_proposal_change(self, body: PromoProposalChange, user_id: str = None) -> bool:
        """Метод для Редактирование предложения на промо"""


class PromoService(AbstractPromo):

    def __init__(self, promo_client: Client1cPromoService):
        self._promo_client = promo_client

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception("при получении данных произошла ошибка")

        if not isinstance(content, dict) and content.status_code == 400:
            raise PromoException(*json.loads(content.body).get("messages"))

        if content.get("error"):
            raise PromoException(*content.get("messages"))

    async def get_cells_available(self, supplier_id=None, date_to=None):
        content = await self._promo_client.get_cells_available(supplier_id, date_to)
        self._validate(content)
        return content.get("data")

    async def get_cities(self):
        content = await self._promo_client._cities.get_all()
        self._validate(content)
        return content.get("data")

    async def get_promo_proposal(self, proposal_id=None):
        content = await self._promo_client.get_proposal_status(proposal_id)
        self._validate(content)
        return content.get("data")

    async def get_promo_agreement(self, proposal_id=None):
        content = await self._promo_client.get_agreement(proposal_id)
        self._validate(content)
        return content.get("data")

    async def promo_proposal_approval(self, body: PromoProposalApproval, user_id=None):
        content = await self._promo_client.send_for_approval(user_id, keys_to_camelcase(body.dict()))
        self._validate(content)
        return content.get("data")

    async def promo_proposal_create(self, body: PromoProposalCreate, user_id=None):
        content = await self._promo_client.create_proposal(user_id, keys_to_camelcase(body.dict()))
        self._validate(content)
        return content.get("data")

    async def promo_proposal_change(self, body: PromoProposalChange, user_id=None):
        content = await self._promo_client.edit_proposal(user_id, keys_to_camelcase(body.dict()))
        self._validate(content)
        return True

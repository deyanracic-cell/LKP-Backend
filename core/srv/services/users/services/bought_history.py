import dataclasses
from typing import Optional, Union

from loguru import logger
from odmantic import ObjectId

from core.api.apps.auth.v1.models import User
from core.api.apps.mobile.v1.schemas.personal.data import BoughtHistoryData
from core.srv.api.processing_new.apps.processing import ProcessingApps
from core.srv.db.repositories.city import CityMongoRepository
from core.srv.db.repositories.partners import PartnerMongoRepository
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.services.core.services import BaseService
from core.srv.services.loggers import services_pipeline_logger
from core.srv.services.users.exceptions import BaseUserException


@dataclasses.dataclass
class BoughtHistoryService(BaseService):
    """
    Сервис для получения покупок клиента
    """
    _user_repository: UserMongoRepository
    _partner_repository: PartnerMongoRepository
    _city_repository: CityMongoRepository

    async def _history(self, history, partner, city) -> [BoughtHistoryData]:
        result = []
        if history.rows:
            for item in history.rows:
                if partner is not None and str(item.partnerId) != partner.guid:
                    continue

                location = item.location

                bonuses = 0
                history_discount = 0
                item_data = item.data
                if item_data and item_data.rewards:
                    for reward in item_data.rewards:
                        if reward.rewardType == 'Bonus':
                            bonuses += reward.amount.amount
                        elif reward.rewardType == 'Discount':
                            history_discount += reward.amount.amount

                partner_picture = None

                # Это костыль, т.к. в процессинге "Раз Два", а в монге "РазДва"
                # по правильному они должны получаться по GUID'у, а не по имени
                proc_brand_name = item.brand.name
                if proc_brand_name:
                    proc_brand_name = proc_brand_name.replace(" ", "")

                partner_db = await self._partner_repository.get_partner_by_name(proc_brand_name)
                if partner_db is not None:
                    partner_picture = partner_db.picture

                data = BoughtHistoryData(
                    receiptId=item_data.externalPurchaseId,
                    checkNumber=item_data.chequeNumber,
                    date=item.dateTime,
                    summ=item_data.amount.amount,
                    logo=partner_picture,
                    bonuses=bonuses,
                    historyDiscount=history_discount,
                    address=location.description if location else None,
                    shopId=str(location.locationId) if location else None
                )

                if city and location:
                    if location.city.name == city.name:
                        result.append(data)
                else:
                    result.append(data)

        return result

    async def _bought_history(self, user: User,
                              partner_id: Union[str, Optional[ObjectId]],
                              city_id: Union[str, Optional[ObjectId]],
                              limit: int,
                              offset: int) -> [BoughtHistoryData]:

        bought_history = await ProcessingApps.get_bought_history_app().service.get_bought_history(user, limit, offset)

        city = await self._city_repository.get_city_by_id(city_id) if city_id else None
        partner = await self._partner_repository.get_partner_by_id(partner_id) if partner_id else None

        history = await self._history(bought_history, partner, city)
        return history

    @logger.catch(exclude=BaseUserException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def bought_history(self, user: User,
                             partner_id: Union[str, Optional[ObjectId]],
                             city_id: Union[str, Optional[ObjectId]],
                             limit: int = 100,
                             offset: int = 0) -> [BoughtHistoryData]:
        """История покупок"""
        return await self._bought_history(user, partner_id, city_id, limit, offset)

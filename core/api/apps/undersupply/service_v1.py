import abc
import json

from typing import Optional, List
from core.api.apps.outsourcing.utils import add_parameter
from core.api.apps.undersupply.exceptions import UndersupplyException
from core.api.apps.undersupply.schemas.body import UndersupplySetStatus, UndersupplyUploadFromExcel, \
    PenaltyRegistryConfirm, PenaltyRegistrySave
from core.api.apps.undersupply.schemas.data import UndersupplyActualServiceLevelItem, UndersupplyTableData, \
    PenaltyInfo, PenaltyRegistry, Value, UndersupplyParams, AttachmentsRegistrySuccessData
from core.api.apps.undersupply.schemas.data import UndersupplyActualServiceLevelItem, UndersupplyTableData, \
    PenaltyInfo, PenaltyRegistry, Value, UndersupplyParams
from core.srv.config import LKP_1C_URL
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


class AbstractUndersupply(abc.ABC):
    __client1C: AbstractClient1c

    @abc.abstractmethod
    async def get_actual_service_level(self, supplier_id: str = None,
                                       date_from: Optional[str] = None,
                                       date_to: Optional[str] = None,
                                       stores: Optional[str] = None,
                                       producers: Optional[str] = None,
                                       segments: Optional[str] = None) -> UndersupplyActualServiceLevelItem:
        """Метод для получения данных отчёта "Актуальный уровень сервиса поставщика"""

    @abc.abstractmethod
    async def get_undersupply_table(self, supplier_id: str = None,
                                    status: Optional[str] = None,
                                    date_from: Optional[str] = None,
                                    date_to: Optional[str] = None,
                                    limit: Optional[int] = 1000000,
                                    offset: Optional[int] = 0,
                                    sort: Optional[str] = None,
                                    stores: Optional[str] = None,
                                    producers: Optional[str] = None,
                                    name: Optional[str] = None,
                                    code: Optional[str] = None,
                                    order_number: Optional[str] = None,
                                    ttn_number: Optional[str] = None) -> UndersupplyTableData:
        """Метод для получения состава таблицы рабочего стола поставщика"""

    @abc.abstractmethod
    async def get_undersupply_params(self, order_num: str = None,
                                     order_date: Optional[str] = None,
                                     nom_code: Optional[str] = None,
                                     state: Optional[str] = None,
                                     arrive_date: Optional[str] = None,
                                     date_from: Optional[str] = None,
                                     date_to: Optional[str] = None) -> UndersupplyParams:
        """Метод для получения параметров групповой операции"""

    @abc.abstractmethod
    async def get_undersupply_excel(self, state: str = None,
                                    supplier_id: Optional[str] = None,
                                    stores_code: Optional[str] = None,
                                    wares_code: Optional[str] = None,
                                    order_code: Optional[str] = None,
                                    order_date: Optional[str] = None) -> str:
        """Метод для сохранения в эксель данных рабочего стола недопоставок(Менеджер)"""

    @abc.abstractmethod
    async def get_reason_all(self) -> List[Value]:
        """Метод для получения причины недопоставки"""

    @abc.abstractmethod
    async def set_status(self, body: UndersupplySetStatus) -> bool:
        """Метод для изменения статуса заказа"""

    @abc.abstractmethod
    async def upload_from_excel(self, body: UndersupplyUploadFromExcel) -> bool:
        """Метод для загрузки информации о недопоставках из excel"""


class UndersupplyService(AbstractUndersupply):

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()

    @staticmethod
    def _validate(content):
        if isinstance(content, bytes):
            return

        if not content:
            raise Exception(f'при получении данных произошла ошибка')

        if not isinstance(content, dict) and content.status_code == 400:
            raise UndersupplyException(*json.loads(content.body).get('messages'))

        if content.get('error'):
            raise UndersupplyException(*content.get('messages'))

        # data = content.get('data')
        #
        # if data is None:
        #     raise UndersupplyException('при получении данных произошла ошибка')

    @staticmethod
    def _add_parameter(name: str, value, params):
        if value:
            params[name] = value
        return params

    async def get_actual_service_level(self, supplier_id=None,
                                       date_from=None,
                                       date_to=None,
                                       stores=None,
                                       producers=None,
                                       segments=None):
        params = {}
        params = self._add_parameter('stores', stores, params)
        params = self._add_parameter('producers', producers, params)
        params = self._add_parameter('segments', segments, params)
        url = f'{LKP_1C_URL}undersupply/reports/actualServiceLevel/{supplier_id}/{date_from}/{date_to}/'
        content = await self.__client1C.get(url, MethodResult.Data, params=params)

        self._validate(content)

        return content.get('data')

    async def get_undersupply_table(self, supplier_id=None,
                                    status=None,
                                    date_from=None,
                                    date_to=None,
                                    limit=None,
                                    offset=None,
                                    sort=None,
                                    stores=None,
                                    producers=None,
                                    name=None,
                                    code=None,
                                    order_number=None,
                                    ttn_number=None):
        params = {}

        params = self._add_parameter('limit', limit, params)
        params = self._add_parameter('sort', sort, params)
        params = self._add_parameter('name', name.replace(" ", "%20") if name else name, params)
        params = self._add_parameter('code', code, params)

        if not offset is None:
            params['offset'] = offset

        params = self._add_parameter('stores', stores, params)
        params = self._add_parameter('producers', producers, params)
        params = self._add_parameter('orderNumber', order_number, params)
        params = self._add_parameter('ttnNumber', ttn_number, params)

        url = f'{LKP_1C_URL}undersupply/supplier/tableComposition/{supplier_id}/{status}/{date_from}/{date_to}/'
        content = await self.__client1C.get(url, MethodResult.Data, params=params)

        self._validate(content)

        return content.get('data')

    async def get_undersupply_params(self, order_num=None,
                                     order_date=None,
                                     nom_code=None,
                                     state=None,
                                     arrive_date=None,
                                     date_from=None,
                                     date_to=None):
        if date_from is not None and date_to is not None:
            url = f'{LKP_1C_URL}undersupply/operations/batch/parameters/{order_num}/{order_date}/{nom_code}/' \
                  f'{state}/{arrive_date}/{date_from}/{date_to}/'
        else:
            url = f'{LKP_1C_URL}undersupply/operations/batch/parameters/{order_num}/{order_date}/{nom_code}/{state}/' \
                  f'{arrive_date}/'

        content = await self.__client1C.get(url, MethodResult.Data)

        self._validate(content)

        return content.get('data')

    async def get_undersupply_excel(self, state=None,
                                    supplier_id=None,
                                    stores_code=None,
                                    wares_code=None,
                                    order_code=None,
                                    order_date=None):
        params = {}

        params = self._add_parameter('orderDate', order_date, params)
        params = self._add_parameter('orderNumber', order_code, params)
        params = self._add_parameter('wares', wares_code, params)
        params = self._add_parameter('stores', stores_code, params)

        url = f'{LKP_1C_URL}undersupply/excel/supplier/{state}/{supplier_id}/'
        content = await self.__client1C.get(url, MethodResult.Data, params=params)

        self._validate(content)

        return content
        # return content.get('data')

    async def get_reason_all(self):
        url = LKP_1C_URL + '/undersupply/reason/all/'
        content = await self.__client1C.get(url, MethodResult.Data)

        self._validate(content)
        return content.get('data')

    async def set_status(self, body: UndersupplySetStatus):
        url = f"{LKP_1C_URL}undersupply/order/status/"
        content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))
        self._validate(content)
        return True

    async def upload_from_excel(self, body: UndersupplyUploadFromExcel):
        url = f"{LKP_1C_URL}undersupply/excel/"
        content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))
        self._validate(content)
        return True


class AbstractPenalty(abc.ABC):
    __client1C: AbstractClient1c

    @abc.abstractmethod
    async def get_penalty(self, supplier_id: str = None) -> PenaltyInfo:
        """Метод для получения уведомление о штрафах поставщику"""

    @abc.abstractmethod
    async def get_registry(self,
                           supplier_id: str = None,
                           date_from: Optional[str] = None,
                           date_to: Optional[str] = None,
                           segments: Optional[str] = None,
                           producers: Optional[str] = None,
                           store_formats: Optional[str] = None,
                           is_promo: Optional[bool] = None,
                           manager_solutions: Optional[str] = None
                           ) -> List[PenaltyRegistry]:
        """Метод для получения состав реестра штрафов поставщика"""

    @abc.abstractmethod
    async def get_payment(self) -> List[Value]:
        """Метод для получения состав реестра штрафов поставщика"""

    @abc.abstractmethod
    async def confirm_registry(self, body: List[PenaltyRegistryConfirm]) -> bool:
        """Метод для формирования счёта на оплату"""

    @abc.abstractmethod
    async def save_registry(self, body: List[PenaltyRegistrySave]) -> bool:
        """Метод для сохранения изменения формы реестра штрафов поставщика"""

    @abc.abstractmethod
    async def get_attachments(self, supplier_id: str = None, segment: str = None, date: str = None) -> List[AttachmentsRegistrySuccessData]:
        """Метод для получения отчета excel """


class PenaltyService(AbstractPenalty):

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception(f'при получении данных произошла ошибка')

        if not isinstance(content, dict) and content.status_code == 400:
            raise UndersupplyException(*json.loads(content.body).get('messages'))

        if content.get('error'):
            raise UndersupplyException(*content.get('messages'))

        # data = content.get('data')
        #
        # if data is None:
        #     raise UndersupplyException('при получении данных произошла ошибка')

    async def get_penalty(self, supplier_id=None):
        url = LKP_1C_URL + f'/undersupply/penalty/information/supplier/{supplier_id}'
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')

    async def get_registry(self,
                           supplier_id=None,
                           date_from=None,
                           date_to=None,
                           segments=None,
                           producers=None,
                           store_formats=None,
                           is_promo=None,
                           manager_solutions=None
                           ):
        url = LKP_1C_URL + f'/undersupply/penalty/registry/supplier/{supplier_id}/{date_from}/{date_to}'

        params = {}
        if segments:
            params = add_parameter('segments', segments.split(','), params)
        if producers:
            params = add_parameter('producers', producers.split(','), params)
        if store_formats:
            params = add_parameter('storeFormats', store_formats.split(','), params)
        params = add_parameter('isPromo', str(is_promo), params)
        if manager_solutions:
            params = add_parameter('managerSolutions', manager_solutions.split(','), params)

        content = await self.__client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get('data')

    async def get_payment(self):
        url = LKP_1C_URL + '/undersupply/penalty/supplier/paymentOptions'
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')

    async def confirm_registry(self, body: List[PenaltyRegistryConfirm]):
        url = f"{LKP_1C_URL}undersupply/penalty/registry/supplier/confirm"
        content = await self.__client1C.post(url, keys_to_camelcase([n.dict() for n in body]))
        self._validate(content)
        return True

    async def save_registry(self, body: List[PenaltyRegistrySave]):
        url = f"{LKP_1C_URL}undersupply/penalty/registry/supplier/save"
        content = await self.__client1C.post(url, keys_to_camelcase([n.dict() for n in body]))
        self._validate(content)
        return True

    async def get_attachments(self, supplier_id=None, segment=None, date=None):
        url = f'{LKP_1C_URL}undersupply/penalty/registry/attachments/{supplier_id}/{date}/{segment}'
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')

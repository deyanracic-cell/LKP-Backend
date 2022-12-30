import abc
from datetime import datetime
import json

from typing import Optional, List

from core.base.data import ObjectData
from core.api.apps.scheduledelivery.models import Settings
from core.api.apps.scheduledelivery.exceptions import ScheduleDeliveryException
from core.api.apps.scheduledelivery.schemas.body import ScheduleDeliveryApplicationBody, \
    ScheduleDeliverySendApplicationBody, ScheduleDeliveryChgApprovalApplicationBody, ScheduleDeliverySettingsEditBody, \
    ScheduleDeliveryConditionsDeleteBody
from core.api.apps.scheduledelivery.schemas.data import ScheduleDeliveryData, ScheduleDeliveryConditionData, \
    ScheduleDeliveryApplicationsData, ScheduleDeliveryApplicationConditionSuccessData, ApplicationStatusData, \
    ApplicationsStatisticsData, SettingsData, PossibleOptionsData, PeriodData
from core.srv.config import LKP_1C_URL
from core.srv.db.mongodb import engine
from core.srv.func.func import keys_to_camelcase
from core.srv.messages_log import MessagesLog
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


class AbstractCommon(abc.ABC):
    __client1C: AbstractClient1c

    @abc.abstractmethod
    async def get_available_sending(self, login: str = None) -> List[ObjectData]:
        """Метод для получения способы отправки"""

    @abc.abstractmethod
    async def get_settings(self, supplier_id: str = None) -> Optional[SettingsData]:
        """Метод для получения настроек"""

    @abc.abstractmethod
    async def settings_edit(self, login: str, body: ScheduleDeliverySettingsEditBody) -> bool:
        """Метод для сохранения настроек"""

    @abc.abstractmethod
    async def get_possible_options(self, supplier_id: str = None) -> List[PossibleOptionsData]:
        """Метод для получения соответствия товарных групп + производителей + ТР"""

    @abc.abstractmethod
    async def get_temporary_period(self) -> Optional[PeriodData]:
        """Метод для получения периода временных графиков"""

    @abc.abstractmethod
    async def get_prohibition_period(self) -> Optional[PeriodData]:
        """Метод для получения периода запрета даты применения для регулярных графиков"""


class CommonService(AbstractCommon):

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception(f'при получении данных произошла ошибка')

        if not isinstance(content, dict) and content.status_code >= 400:
            raise ScheduleDeliveryException(*json.loads(content.body).get('messages'))

        if content.get('error'):
            raise ScheduleDeliveryException(*content.get('messages'))

        data = content.get('data')

        if data is None:
            raise ScheduleDeliveryException('при получении данных произошла ошибка')

    async def get_available_sending(self, supplier_id=None):
        url = f"{LKP_1C_URL}scheduleDelivery/supplier/availableSendingMethods/{supplier_id}"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')

    async def get_settings(self, login=None):
        settings = await engine.find_one(Settings, Settings.login == login)
        return settings if settings else {"crash_by_region": False, "crash_by_city": True}

    async def settings_edit(self, login, body: ScheduleDeliverySettingsEditBody):
        settings = Settings(login=login, crash_by_region=body.crash_by_region, crash_by_city=body.crash_by_city)
        await engine.save(settings)
        return True

    async def get_possible_options(self, supplier_id=None):
        url = f"{LKP_1C_URL}scheduleDelivery/supplier/possibleOptions/{supplier_id}"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')

    async def get_temporary_period(self):
        url = f"{LKP_1C_URL}scheduleDelivery/supplier/temporaryPeriod"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')
        # return {"dateFrom": "2022-12-20", "dateTo": "2022-12-30"}

    async def get_prohibition_period(self):
        url = f"{LKP_1C_URL}scheduleDelivery/supplier/regularProhibitionPeriod"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')
        # return {"dateFrom": "2022-12-20", "dateTo": "2022-12-30"}


class AbstractSchedule(abc.ABC):
    __client1C: AbstractClient1c

    @abc.abstractmethod
    async def get_schedule_delivery(self, supplier_id: str = None,
                                    date_from: Optional[str] = None,
                                    date_to: Optional[str] = None,
                                    stores: Optional[str] = None) -> List[ScheduleDeliveryData]:
        """Метод для получения графика доставки"""

    @abc.abstractmethod
    async def get_excel_schedule_delivery(self, supplier_id: str = None,
                                          date_from: Optional[str] = None,
                                          date_to: Optional[str] = None,
                                          stores: Optional[str] = None) -> str:
        """Метод для получения эксель графика доставки"""


class ScheduleService(AbstractSchedule):

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception(f'при получении данных произошла ошибка')

        if not isinstance(content, dict) and content.status_code >= 400:
            raise ScheduleDeliveryException(*json.loads(content.body).get('messages'))

        if content.get('error'):
            raise ScheduleDeliveryException(*content.get('messages'))

        data = content.get('data')

        if data is None:
            raise ScheduleDeliveryException('при получении данных произошла ошибка')

    @staticmethod
    def _add_parameter(name: str, value, params):
        if value:
            params[name] = value
        return params

    async def get_schedule_delivery(self, supplier_id=None,
                                    date_from=None,
                                    date_to=None,
                                    stores=None):
        params = {}
        params = self._add_parameter('stores', stores, params)
        url = f'{LKP_1C_URL}scheduleDelivery/supplier/operationalSchedule/{supplier_id}/{date_from}/{date_to}/'
        content = await self.__client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get('data')

    async def get_excel_schedule_delivery(self, supplier_id=None,
                                          date_from=None,
                                          date_to=None,
                                          stores=None):
        params = {}
        params = self._add_parameter('stores', stores, params)
        url = f'{LKP_1C_URL}scheduleDelivery/supplier/operationalSchedule/excel/{supplier_id}/{date_from}/{date_to}/'
        content = await self.__client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get('data')


class AbstractCondition(abc.ABC):
    __client1C: AbstractClient1c

    @abc.abstractmethod
    async def get_schedule_delivery_conditions(self, supplier_id: str = None,
                                               stores: Optional[str] = None,
                                               crash_by_region: Optional[str] = None,
                                               crash_by_city: Optional[str] = None,
                                               ) -> List[ScheduleDeliveryConditionData]:
        """Метод для получения условий графика доставки"""

    @abc.abstractmethod
    async def get_excel_schedule_delivery_conditions(self, supplier_id: str = None,
                                                     stores: Optional[str] = None) -> str:
        """Метод для получения условий графика доставки"""


class ConditionService(AbstractCondition):

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception(f'при получении данных произошла ошибка')

        if not isinstance(content, dict) and content.status_code >= 400:
            raise ScheduleDeliveryException(*json.loads(content.body).get('messages'))

        if content.get('error'):
            raise ScheduleDeliveryException(*content.get('messages'))

        data = content.get('data')

        if data is None:
            raise ScheduleDeliveryException('при получении данных произошла ошибка')

    @staticmethod
    def _add_parameter(name: str, value, params):
        if value and value != "None":
            params[name] = value
        return params

    async def get_schedule_delivery_conditions(self, supplier_id=None,
                                               stores=None, crash_by_region=None, crash_by_city=None,
                                               temporary_or_regular=None):
        params = {}
        params = self._add_parameter('stores', stores, params)
        params = self._add_parameter('groupByCity', crash_by_city, params)
        params = self._add_parameter('groupByRegion', crash_by_region, params)
        params = self._add_parameter('temporaryOrRegular', temporary_or_regular, params)
        current_date = datetime.now().date()
        url = f"{LKP_1C_URL}scheduleDelivery/supplier/scheduleDeliveryConditions/{supplier_id}/{current_date}/"
        content = await self.__client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get('data')

    async def get_excel_schedule_delivery_conditions(self, supplier_id=None, stores=None):
        params = {}
        params = self._add_parameter('stores', stores, params)
        current_date = datetime.now().date()
        url = f'{LKP_1C_URL}scheduleDelivery/supplier/scheduleDeliveryConditions/excel/{supplier_id}/{current_date}/'
        content = await self.__client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get('data')


class AbstractApplication(abc.ABC):
    __client1C: AbstractClient1c

    @abc.abstractmethod
    async def get_schedule_delivery_applications(self, supplier_id: str = None,
                                                 user_uuid: str = None,
                                                 sd_application_id: str = None,
                                                 date_from: Optional[str] = None,
                                                 date_to: Optional[str] = None,
                                                 stores: Optional[str] = None,
                                                 status: Optional[str] = None,
                                                 authors: Optional[str] = None,
                                                 ) -> List[ScheduleDeliveryApplicationsData]:
        """Метод для получения заявок на изменения условий  графика доставки"""

    @abc.abstractmethod
    async def get_schedule_delivery_application_condition(self, application_id: str = None
                                                          ) -> ScheduleDeliveryApplicationConditionSuccessData:
        """Метод для получения  текущие и новые данные условий поставок по заявке"""

    @abc.abstractmethod
    async def get_applications_status(self) -> List[ApplicationStatusData]:
        """Метод для получения  статусы заявок на изменения условий график"""

    @abc.abstractmethod
    async def get_applications_from(self, supplier_id: str = None, ) -> List[ObjectData]:
        """Метод для получения  список постановщиков заявок на изменения условий график"""

    @abc.abstractmethod
    async def get_applications_statistics(self, supplier_id: str = None, ) -> List[ApplicationsStatisticsData]:
        """Метод для получения  информацию по заявкам для виджета"""

    @abc.abstractmethod
    async def application_add(self, body: ScheduleDeliveryApplicationBody) -> str:
        """Метод для сохранения  завявки на изменение графика"""

    @abc.abstractmethod
    async def application_send(self, body: ScheduleDeliverySendApplicationBody) -> bool:
        """Метод для отправления  завявки на изменение графика"""

    @abc.abstractmethod
    async def application_change_approval(self, body: ScheduleDeliveryChgApprovalApplicationBody) -> bool:
        """Метод для Изменяет статус согласования"""

    @abc.abstractmethod
    async def application_delete(self, body: ScheduleDeliverySendApplicationBody) -> bool:
        """Метод для Удаляет, если возможно, заявку"""

    @abc.abstractmethod
    async def application_conditions_delete(self, body: ScheduleDeliveryConditionsDeleteBody) -> str:
        """Метод для удаления условий графика доставки"""

    @abc.abstractmethod
    async def application_preview(self, body: ScheduleDeliveryApplicationBody) -> List[ScheduleDeliveryConditionData]:
        """Метод для предпросмотра условий после создания заявки"""


class ApplicationService(AbstractApplication):

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()
        self.messages_log = MessagesLog()

    @staticmethod
    def _validate_error(content):
        if not content:
            raise Exception(f'при получении данных произошла ошибка')

        if not isinstance(content, dict) and content.status_code >= 400:
            raise ScheduleDeliveryException(*json.loads(content.body).get('messages'))

        if content.get('error'):
            raise ScheduleDeliveryException(*content.get('messages'))

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception(f'при получении данных произошла ошибка')

        if not isinstance(content, dict) and content.status_code >= 400:
            raise ScheduleDeliveryException(*json.loads(content.body).get('messages'))

        if content.get('error'):
            raise ScheduleDeliveryException(*content.get('messages'))

        data = content.get('data')

        if data is None:
            raise ScheduleDeliveryException('при получении данных произошла ошибка')

    @staticmethod
    def _add_parameter(name: str, value, params):
        if value:
            params[name] = value
        return params

    async def get_schedule_delivery_applications(self, supplier_id=None,
                                                 user_uuid=None,
                                                 sd_application_id=None,
                                                 date_from=None,
                                                 date_to=None,
                                                 stores=None,
                                                 status=None,
                                                 authors=None):
        params = {}
        params = self._add_parameter('sdApplicationId', sd_application_id, params)
        params = self._add_parameter('dateFrom', date_from, params)
        params = self._add_parameter('dateTo', date_to, params)
        params = self._add_parameter('stores', stores, params)
        params = self._add_parameter('status', status, params)
        params = self._add_parameter('authors', authors, params)
        url = f"{LKP_1C_URL}scheduleDelivery/applications/{supplier_id}/{user_uuid}/"
        content = await self.__client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get('data')

    async def get_schedule_delivery_application_condition(self, application_id=None):
        url = f"{LKP_1C_URL}scheduleDelivery/application/{application_id}"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')

    async def get_applications_status(self):
        url = f"{LKP_1C_URL}core/applicationStatuses/scheduleDelivery"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')

    async def get_applications_from(self, supplier_id=None):
        url = f"{LKP_1C_URL}scheduleDelivery/authors/{supplier_id}"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')

    async def get_applications_statistics(self, supplier_id=None):
        url = f"{LKP_1C_URL}scheduleDelivery/applicationsStatistics/{supplier_id}"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')

    async def application_add(self, body: ScheduleDeliveryApplicationBody):
        url = f"{LKP_1C_URL}scheduleDelivery/applicationAdd"
        content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))
        self._validate(content)
        return content.get('data')

    async def application_send(self, body: ScheduleDeliverySendApplicationBody):
        url = f"{LKP_1C_URL}scheduleDelivery/applicationSend"
        content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))
        self._validate_error(content)
        return True

    async def application_change_approval(self, body: ScheduleDeliveryChgApprovalApplicationBody):
        url = f"{LKP_1C_URL}scheduleDelivery/applicationChangeApproval"

        self.messages_log.info(message=f'application_change_approval  Start 1C',
                               definition='application_change_approval')
        content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))

        if not isinstance(content, dict):
            self.messages_log.info(message=f'application_change_approval  After 1C. content1: {content.status_code} {json.loads(content.body).get("messages")}',
                               definition='application_change_approval')

        else:
            self.messages_log.info(message=f'application_change_approval  After 1C. content2: {content.get("messages")}',
                               definition='application_change_approval')

        # self.messages_log.info(message=f'After 1C. content: {str(content)}',
        #                        definition='application_change_approval')
        self._validate_error(content)
        return True

    async def application_delete(self, body: ScheduleDeliverySendApplicationBody):
        url = f"{LKP_1C_URL}scheduleDelivery/applicationDelete"
        content = await self.__client1C.put(url, keys_to_camelcase(body.dict()))
        self._validate_error(content)
        return True

    async def application_conditions_delete(self, body: ScheduleDeliveryConditionsDeleteBody):
        url = f"{LKP_1C_URL}scheduleDelivery/applicationAdd/delete"
        content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))
        self._validate(content)
        return content.get('data')

    async def application_preview(self, body: ScheduleDeliveryApplicationBody):
        url = f"{LKP_1C_URL}scheduleDelivery/application/preview"
        content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))
        self._validate(content)
        return content.get('data')

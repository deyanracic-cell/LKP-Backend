import abc
import json
from typing import List

from core.api.apps.price_change.exceptions import ApplicationSendException, PriceChangeException
from core.api.apps.price_change.schemas.body import (
    IDBody,
    PriceChangeApplicationAdd,
    PriceChangeApplicationAttachmentsAdd,
    PriceChangeApplicationData,
    PriceChangeApplicationReApproveData,
    PriceChangeApplicationSendToApproveData,
)
from core.api.apps.price_change.schemas.data import (
    ApplicationGetData,
    ApplicationsData,
    ApplicationsStatisticsData,
    ApplicationWaresListData,
    IdData,
    Value,
    WaresGroupListWaresData,
    WaresGroupsData,
    WaresHistoryData,
    WaresRulesData,
)
from core.srv.config import LKP_1C_URL
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


class AbstractPriceChange(abc.ABC):
    __client1C: AbstractClient1c

    @abc.abstractmethod
    async def get_wares_groups(self, supplier_id: str = None, show_disabled: bool = None) -> List[WaresGroupsData]:
        """Метод для получения списка доступных сегментов и дат переоценки"""

    @abc.abstractmethod
    async def get_applications(self, supplier_id: str = None, application_id: str = None) -> List[ApplicationsData]:
        """Метод для получения списка заявок на переоценку"""

    @abc.abstractmethod
    async def get_excel(self, supplier_id: str = None, wares_group: str = None) -> str:
        """Метод для получения отчета excel"""

    @abc.abstractmethod
    async def get_wares_group_list_wares(
        self, supplier_id: str = None, wares_group: str = None, activity: bool = None, searched_wares: str = None
    ) -> List[WaresGroupListWaresData]:
        """Метод для получения списка товаров прайс-листа"""

    @abc.abstractmethod
    async def get_directions(self) -> List[Value]:
        """Метод для получения списка форматов магазинов при создани заявок"""

    @abc.abstractmethod
    async def application_add(self, body: PriceChangeApplicationAdd) -> IdData:
        """Метод для сохранения заявки на изменения цен"""

    @abc.abstractmethod
    async def application_chg(self, application_id: str, body: PriceChangeApplicationAdd) -> IdData:
        """Метод для изменения заявки на изменения цен"""

    @abc.abstractmethod
    async def get_wares_history(self, supplier_id: str, wares: str, wares_group: str) -> List[WaresHistoryData]:
        """Метод для получения истории изменения цены у номенклатуры"""

    @abc.abstractmethod
    async def get_wares_history_excel(self, supplier_id: str, wares: str, wares_group: str) -> str:
        """Метод для получения excel истории изменения цены у номенклатуры"""

    @abc.abstractmethod
    async def get_application(
        self, application_id: str = None, activity: bool = None, searched_wares: str = None
    ) -> ApplicationGetData:
        """Метод для получения информации о заявке"""

    @abc.abstractmethod
    async def get_wares_from_excel(
        self,
        supplier_id: str = None,
        wares_group: str = None,
        application_id: str = None,
        body: PriceChangeApplicationData = None,
    ) -> List[ApplicationWaresListData]:
        """Метод для получения списка товраов и новых цен в экселе"""

    @abc.abstractmethod
    async def get_excel_application(self, application_id: str = None) -> str:
        """Метод для получения отчета заявки excel"""

    @abc.abstractmethod
    async def application_cancel_formation(self, body: PriceChangeApplicationReApproveData) -> str:
        """Метод для отмены формирования заявки"""

    @abc.abstractmethod
    async def application_re_approve(self, body: PriceChangeApplicationReApproveData) -> str:
        """Метод для отправки заявки на согласование"""

    @abc.abstractmethod
    async def application_send_to_approve(self, body: PriceChangeApplicationSendToApproveData) -> str:
        """Метод для пересогласования заявки"""

    @abc.abstractmethod
    async def get_application_attachments(self, application_id: str, file_id: str = None):
        """Метод для получения списка файлов"""

    @abc.abstractmethod
    async def post_application_attachment(self, application_id: str, body: PriceChangeApplicationAttachmentsAdd) -> str:
        """Метод для прикрепления файла"""

    @abc.abstractmethod
    async def del_application_attachment(self, application_id: str, body: IDBody):
        """Метод для удаления файла"""

    @abc.abstractmethod
    async def get_wares_rules(self) -> WaresRulesData:
        """Метод для получения списка правид для изменения цен"""

    @abc.abstractmethod
    async def get_applications_statistics(
        self,
        supplier_id: str = None,
    ) -> List[ApplicationsStatisticsData]:
        """Метод для получения информацию по заявкам для виджета"""


class PriceChangeService(AbstractPriceChange):

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()

    @staticmethod
    def _add_parameter(name: str, value, params):
        if value:
            params[name] = value
        return params

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception("при получении данных произошла ошибка")

        if not isinstance(content, dict) and content.status_code == 400:
            raise PriceChangeException(*json.loads(content.body).get("messages"))

        if content.get("error"):
            raise PriceChangeException(*content.get("messages"))

    async def get_wares_groups(self, supplier_id=None, show_disabled=None):
        params = {}
        # params = self._add_parameter('showDisable', int(show_disabled), params)
        params["showDisabled"] = int(show_disabled)
        url = f"{LKP_1C_URL}price/priceGroups/{supplier_id}/"
        content = await self.__client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get("data")

    async def get_applications(self, supplier_id=None, application_id: str = None) -> List:
        try:
            url = f"{LKP_1C_URL}price/applications/{supplier_id}/"
            content = await self.__client1C.get(
                url=url, method_result=MethodResult.Data, params={"priceChangeAppId": application_id}
            )
            self._validate(content)
            if content["error"]:
                raise ApplicationSendException(
                    status_code=content.status_code, detail="Ошибка при получении ответа из 1С"
                )
        except ApplicationSendException:
            raise
        except Exception as e:
            raise PriceChangeException(e)
        return content.get("data")

    async def get_created_applications(self, supplier_id=None, application_id: List[str] = None) -> List:
        res = []
        try:
            for id in application_id:
                url = f"{LKP_1C_URL}price/applications/{supplier_id}/"
                content = await self.__client1C.get(
                    url=url, method_result=MethodResult.Data, params={"priceChangeAppId": id}
                )
                self._validate(content)
                if content["error"]:
                    raise ApplicationSendException(
                        status_code=content.status_code, detail="Ошибка при получении ответа из 1С"
                    )
                res += content.get("data")
        except ApplicationSendException:
            raise
        except Exception as e:
            raise PriceChangeException(e)
        return res

    async def get_applications_of_send(self, supplier_id=None, application_id: List[str] = None):
        res = []
        try:
            for id in application_id:
                url = f"{LKP_1C_URL}price/applications/{supplier_id}/"
                content = await self.__client1C.get(
                    url=url, method_result=MethodResult.Data, params={"priceChangeAppId": id if id else ""}
                )
                self._validate(content)
                if content["error"]:
                    raise ApplicationSendException(
                        status_code=content.status_code, detail="Ошибка при получении ответа из 1С"
                    )
                res.append(content.get("data")[0])
        except ApplicationSendException:
            raise
        except Exception as e:
            raise PriceChangeException(e)
        return res

    async def get_excel(self, supplier_id=None, wares_group=None):
        url = f"{LKP_1C_URL}price/excel/{supplier_id}/{wares_group}"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def get_wares_group_list_wares(self, supplier_id=None, wares_group=None, activity=None, searched_wares=None):
        params = {}
        params["activity"] = int(activity)
        params = self._add_parameter("searchedWares", searched_wares, params)
        url = f"{LKP_1C_URL}price/waresList/{supplier_id}/{wares_group}"
        content = await self.__client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get("data")

    async def get_directions(self):
        url = f"{LKP_1C_URL}price/directions"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def application_add(self, body):
        url = f"{LKP_1C_URL}price/application/new"
        content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))
        self._validate(content)
        data = content.get("data")
        print(data)
        return data

    async def application_chg(self, application_id, body):
        url = f"{LKP_1C_URL}price/application/{application_id}"
        content = await self.__client1C.put(url, keys_to_camelcase(body.dict()))
        self._validate(content)
        data = content.get("data")
        return IdData(id=data)

    async def get_wares_history(self, supplier_id, wares, wares_group):
        url = f"{LKP_1C_URL}price/history/wares/{wares}/{supplier_id}/{wares_group}"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def get_wares_history_excel(self, supplier_id, wares, wares_group):
        url = f"{LKP_1C_URL}price/history/excel/wares/{wares}/{supplier_id}/{wares_group}"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def get_application(self, application_id=None, activity=None, searched_wares=None):
        params = {}
        params["activity"] = int(activity)
        params = self._add_parameter("searchedWares", searched_wares, params)
        url = f"{LKP_1C_URL}price/application/{application_id}"
        content = await self.__client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get("data")

    async def get_wares_from_excel(self, supplier_id=None, wares_group=None, application_id=None, body=None):
        params = {}
        params = self._add_parameter("applicationId", application_id, params)
        url = f"{LKP_1C_URL}price/application/excel/{supplier_id}/{wares_group}"
        content = await self.__client1C.post(url, keys_to_camelcase(body.dict()), params=params)
        self._validate(content)
        return content.get("data")

    async def get_excel_application(self, application_id=None):
        url = f"{LKP_1C_URL}price/application/{application_id}/excel/"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def application_re_approve(self, body):
        url = f"{LKP_1C_URL}price/application/reApprove/"
        content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))
        self._validate(content)
        return content.get("data")

    async def application_send_to_approve(self, body) -> List:
        res = []
        try:
            for data in body.data:
                await self.application_chg(data.price_change_app_id, data)
                data = data.dict()
                data["user_uuid"] = body.user_uuid
                url = f"{LKP_1C_URL}price/application/sendToApprove/"
                content = await self.__client1C.post(url=url, data=keys_to_camelcase(data))
                self._validate(content)
                if content["error"]:
                    raise ApplicationSendException(
                        status_code=content.status_code, detail="Ошибка при получении ответа из 1С"
                    )
                res.append(content.get("data"))
        except ApplicationSendException:
            raise
        except Exception as e:
            raise PriceChangeException(e)
        return res

    async def application_cancel_formation(self, body):
        url = f"{LKP_1C_URL}price/application/cancelFormation/"
        content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))
        self._validate(content)
        return content.get("data")

    async def get_application_attachments(self, application_id, file_id=None):
        params = {}
        params = self._add_parameter("fileId", file_id, params)
        url = f"{LKP_1C_URL}price/application/{application_id}/attachments"
        content = await self.__client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get("data")

    async def post_application_attachment(self, application_id, body):
        url = f"{LKP_1C_URL}price/application/{application_id}/attachments"
        content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))
        self._validate(content)
        return content.get("data")

    async def del_application_attachment(self, application_id, body):
        url = f"{LKP_1C_URL}price/application/{application_id}/attachments"
        params = {}
        params = self._add_parameter("fileId", body.id, params)
        content = await self.__client1C.delete(url, params=params)
        self._validate(content)

    async def get_wares_rules(self):
        url = f"{LKP_1C_URL}price/wares/rules"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def get_applications_statistics(self, supplier_id=None):
        url = f"{LKP_1C_URL}price/applicationsStatistics/{supplier_id}"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

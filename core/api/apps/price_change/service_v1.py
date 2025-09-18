import abc
import base64
import io
import json
from typing import List

from loguru import logger
from openpyxl import load_workbook
from starlette.exceptions import HTTPException

from core.api.apps.price_change.exceptions import (
    ApplicationGetException,
    ApplicationSendException,
    ExternalServiceException,
    PriceChangeException,
)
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
            raise PriceChangeException("при получении данных произошла ошибка")

        if not isinstance(content, dict) and content.status_code == 400:
            raise PriceChangeException(*json.loads(content.body).get("messages"))

        if content.get("error"):
            raise PriceChangeException(*content.get("messages"))

    @staticmethod
    def _normalize_last_price_in_body(body) -> None:
        """Fill missing or blank last_price with 0.00 in-place prior to sending to 1C."""
        try:
            if hasattr(body, "change_wares") and body.change_wares:
                for item in body.change_wares:
                    if hasattr(item, "regions") and item.regions:
                        for region in item.regions:
                            value = getattr(region, "last_price", None)
                            if value is None:
                                setattr(region, "last_price", 0.00)
                                continue
                            if isinstance(value, str) and value.strip() == "":
                                setattr(region, "last_price", 0.00)
        except (AttributeError, TypeError, ValueError) as e:
            logger.warning(f"Normalization warning (last_price): {e}")

    async def get_wares_groups(self, supplier_id=None, show_disabled=None):
        try:
            params = {}
            # params = self._add_parameter('showDisable', int(show_disabled), params)
            params["showDisabled"] = int(show_disabled)
            url = f"{LKP_1C_URL}price/priceGroups/{supplier_id}/"
            content = await self.__client1C.get(url, MethodResult.Data, params=params)
            self._validate(content)
            return content.get("data")
        except Exception as e:
            logger.error(
                f"Ошибка при получении групп товаров: {e}, supplier_id={supplier_id}, show_disabled={show_disabled}"
            )
            raise ExternalServiceException(f"Ошибка получения групп товаров: {str(e)}") from e

    async def get_applications(self, supplier_id=None, application_id: str = None) -> List:
        try:
            url = f"{LKP_1C_URL}price/applications/{supplier_id}/"
            content = await self.__client1C.get(
                url=url, method_result=MethodResult.Data, params={"priceChangeAppId": application_id}
            )
            self._validate(content)
            if content["error"]:
                raise ApplicationGetException(
                    status_code=content.status_code, detail="Ошибка при получении данных заявки из 1С"
                )
        except ApplicationGetException as e:
            logger.error(f"Ошибка при получении ответа из 1С: {e}, {content}")
            raise
        except Exception as e:
            logger.error(f"Ошибка при получении ответа из 1С: {e}")
            raise PriceChangeException(e) from e
        return content.get("data")

    async def get_created_applications(self, supplier_id=None, application_id: List[str] = None) -> List:
        res = []
        try:
            for i, app_id in enumerate(application_id):
                url = f"{LKP_1C_URL}price/applications/{supplier_id}/"
                content = await self.__client1C.get(
                    url=url, method_result=MethodResult.Data, params={"priceChangeAppId": app_id}
                )
                self._validate(content)
                if content["error"]:
                    raise ApplicationSendException(
                        status_code=content.status_code, detail="Ошибка при получении ответа из 1С"
                    )
                res += content.get("data")
                logger.info(f"Заявка #{i+1} успешно получена: app_id={app_id}")
        except ApplicationSendException as e:
            logger.error(f"Ошибка получения созданной заявки: {e}, supplier_id={supplier_id}")
            raise
        except Exception as e:
            logger.error(f"Неожиданная ошибка при получении созданных заявок: {e}, supplier_id={supplier_id}")
            raise ExternalServiceException(f"Ошибка получения созданных заявок: {str(e)}") from e
        return res

    async def get_applications_of_send(self, supplier_id=None, application_id: List[str] = None):
        res = []
        try:
            for i, app_id in enumerate(application_id):
                url = f"{LKP_1C_URL}price/applications/{supplier_id}/"
                content = await self.__client1C.get(
                    url=url, method_result=MethodResult.Data, params={"priceChangeAppId": app_id if app_id else ""}
                )
                self._validate(content)
                if content["error"]:
                    raise ApplicationSendException(
                        status_code=content.status_code, detail="Ошибка при получении ответа из 1С"
                    )
                res.append(content.get("data")[0])
                logger.info(f"Заявка #{i+1} для отправки успешно получена: app_id={app_id}")
        except ApplicationSendException as e:
            logger.error(f"Ошибка получения заявки для отправки: {e}, supplier_id={supplier_id}")
            raise
        except Exception as e:
            logger.error(f"Неожиданная ошибка при получении заявок для отправки: {e}, supplier_id={supplier_id}")
            raise ExternalServiceException(f"Ошибка получения заявок для отправки: {str(e)}") from e
        return res

    async def get_excel(self, supplier_id=None, wares_group=None):
        try:
            url = f"{LKP_1C_URL}price/excel/{supplier_id}/{wares_group}"
            content = await self.__client1C.get(url, MethodResult.Data)
            self._validate(content)
            return content.get("data")
        except Exception as e:
            logger.error(f"Ошибка при получении Excel файла: {e}, supplier_id={supplier_id}, wares_group={wares_group}")
            raise ExternalServiceException(f"Ошибка получения Excel: {str(e)}") from e

    async def get_wares_group_list_wares(self, supplier_id=None, wares_group=None, activity=None, searched_wares=None):
        try:
            params = {}
            params["activity"] = int(activity)
            params = self._add_parameter("searchedWares", searched_wares, params)
            url = f"{LKP_1C_URL}price/waresList/{supplier_id}/{wares_group}"
            content = await self.__client1C.get(url, MethodResult.Data, params=params)
            self._validate(content)
            return content.get("data")
        except Exception as e:
            logger.error(
                f"Ошибка при получении списка товаров: {e}, supplier_id={supplier_id}, wares_group={wares_group}"
            )
            raise ExternalServiceException(f"Ошибка получения списка товаров: {str(e)}") from e

    async def get_directions(self):
        try:
            url = f"{LKP_1C_URL}price/directions"
            content = await self.__client1C.get(url, MethodResult.Data)
            self._validate(content)
            return content.get("data")
        except Exception as e:
            logger.error(f"Ошибка при получении направлений: {e}")
            raise ExternalServiceException(f"Ошибка получения направлений: {str(e)}") from e

    async def application_add(self, body):
        try:
            # normalize last_price: fill missing with 0 before sending to 1C
            self._normalize_last_price_in_body(body)
            url = f"{LKP_1C_URL}price/application/new"
            content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))
            self._validate(content)
            data = content.get("data")
            logger.info(f"Заявка успешно создана: {data}")
            return data
        except Exception as e:
            logger.error(f"Ошибка при создании заявки: {e}, body={body}")
            raise ExternalServiceException(f"Ошибка создания заявки: {str(e)}") from e

    async def application_chg(self, application_id, body):
        try:
            url = f"{LKP_1C_URL}price/application/{application_id}"
            content = await self.__client1C.put(url, keys_to_camelcase(body.dict()))
            self._validate(content)
            data = content.get("data")
            logger.info(f"Заявка успешно обновлена: application_id={application_id}")
            return IdData(id=data)
        except Exception as e:
            logger.error(f"Ошибка при обновлении заявки: {e}, application_id={application_id}")
            raise ExternalServiceException(f"Ошибка обновления заявки: {str(e)}") from e

    async def get_wares_history(self, supplier_id, wares, wares_group):
        try:
            url = f"{LKP_1C_URL}price/history/wares/{wares}/{supplier_id}/{wares_group}"
            content = await self.__client1C.get(url, MethodResult.Data)
            self._validate(content)
            return content.get("data")
        except Exception as e:
            logger.error(f"Ошибка при получении истории товара: {e}, wares={wares}, supplier_id={supplier_id}")
            raise ExternalServiceException(f"Ошибка получения истории товара: {str(e)}") from e

    async def get_wares_history_excel(self, supplier_id, wares, wares_group):
        try:
            url = f"{LKP_1C_URL}price/history/excel/wares/{wares}/{supplier_id}/{wares_group}"
            content = await self.__client1C.get(url, MethodResult.Data)
            self._validate(content)
            return content.get("data")
        except Exception as e:
            logger.error(f"Ошибка при получении Excel истории товара: {e}, wares={wares}, supplier_id={supplier_id}")
            raise ExternalServiceException(f"Ошибка получения Excel истории товара: {str(e)}") from e

    async def get_application(self, application_id=None, activity=None, searched_wares=None):
        try:
            params = {}
            params["activity"] = int(activity)
            params = self._add_parameter("searchedWares", searched_wares, params)
            url = f"{LKP_1C_URL}price/application/{application_id}"
            content = await self.__client1C.get(url, MethodResult.Data, params=params)
            self._validate(content)
            return content.get("data")
        except Exception as e:
            logger.error(f"Ошибка при получении заявки: {e}, application_id={application_id}")
            raise ExternalServiceException(f"Ошибка получения заявки: {str(e)}") from e

    async def get_wares_from_excel(self, supplier_id=None, wares_group=None, application_id=None, body=None):
        try:
            params = {}
            result = self.validate_excel_from_base64(body.data)

            if not result["is_valid"]:
                error_message = ""
                if result["missing_columns"]:
                    error_message += f"Отсутствуют колонки: {', '.join(result['missing_columns'])}. "

                raise HTTPException(status_code=400, detail=error_message)
            params = self._add_parameter("applicationId", application_id, params)
            url = f"{LKP_1C_URL}price/application/excel/{supplier_id}/{wares_group}"
            content = await self.__client1C.post(url, keys_to_camelcase(body.dict()), params=params)
            self._validate(content)
            return content.get("data")
        except Exception as e:
            logger.error(
                f"Ошибка при получении товаров из Excel: {e}, supplier_id={supplier_id}, "
                f"application_id={application_id}"
            )
            raise ExternalServiceException(f"Ошибка получения товаров из Excel: {str(e)}") from e

    async def get_excel_application(self, application_id=None):
        try:
            url = f"{LKP_1C_URL}price/application/{application_id}/excel/"
            content = await self.__client1C.get(url, MethodResult.Data)
            self._validate(content)
            return content.get("data")
        except Exception as e:
            logger.error(f"Ошибка при получении Excel заявки: {e}, application_id={application_id}")
            raise ExternalServiceException(f"Ошибка получения Excel заявки: {str(e)}") from e

    async def application_re_approve(self, body):
        try:
            url = f"{LKP_1C_URL}price/application/reApprove/"
            content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))
            self._validate(content)
            return content.get("data")
        except Exception as e:
            logger.error(f"Ошибка при повторном согласовании заявки: {e}, body={body}")
            raise ExternalServiceException(f"Ошибка повторного согласования: {str(e)}") from e

    async def application_send_to_approve(self, body) -> List:
        res = []
        try:
            for i, data in enumerate(body.data):
                try:
                    await self.application_chg(data.price_change_app_id, data)
                    data_dict = data.dict()
                    data_dict["user_uuid"] = body.user_uuid
                    url = f"{LKP_1C_URL}price/application/sendToApprove/"
                    content = await self.__client1C.post(url=url, data=keys_to_camelcase(data_dict))
                    self._validate(content)
                    if content["error"]:
                        raise ApplicationSendException(
                            status_code=content.status_code, detail="Ошибка при отправке заявки на согласование из 1С"
                        )
                    res.append(content.get("data"))
                    logger.info(f"Заявка #{i+1} успешно отправлена на согласование: app_id={data.price_change_app_id}")
                except ApplicationSendException as e:
                    logger.error(
                        f"Ошибка отправки заявки #{i+1} на согласование: {e}, app_id={data.price_change_app_id}, "
                        f"user_uuid={body.user_uuid}"
                    )
                    raise
                except Exception as e:
                    logger.error(
                        f"Неожиданная ошибка при отправке заявки #{i+1}: {e}, app_id={data.price_change_app_id}"
                    )
                    raise ExternalServiceException(f"Ошибка отправки заявки на согласование: {str(e)}") from e
        except Exception as e:
            logger.error(
                f"Критическая ошибка в application_send_to_approve: {e}, "
                f"всего заявок: {len(body.data) if body and hasattr(body, 'data') else 0}"
            )
            raise
        return res

    async def application_cancel_formation(self, body):
        try:
            url = f"{LKP_1C_URL}price/application/cancelFormation/"
            content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))
            self._validate(content)
            return content.get("data")
        except Exception as e:
            logger.error(f"Ошибка при отмене формирования заявки: {e}, body={body}")
            raise ExternalServiceException(f"Ошибка отмены формирования заявки: {str(e)}") from e

    async def get_application_attachments(self, application_id, file_id=None):
        try:
            params = {}
            params = self._add_parameter("fileId", file_id, params)
            url = f"{LKP_1C_URL}price/application/{application_id}/attachments"
            content = await self.__client1C.get(url, MethodResult.Data, params=params)
            self._validate(content)
            return content.get("data")
        except Exception as e:
            logger.error(
                f"Ошибка при получении вложений заявки: {e}, application_id={application_id}, file_id={file_id}"
            )
            raise ExternalServiceException(f"Ошибка получения вложений: {str(e)}") from e

    async def post_application_attachment(self, application_id, body):
        try:
            url = f"{LKP_1C_URL}price/application/{application_id}/attachments"
            content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))
            self._validate(content)
            return content.get("data")
        except Exception as e:
            logger.error(f"Ошибка при добавлении вложения: {e}, application_id={application_id}")
            raise ExternalServiceException(f"Ошибка добавления вложения: {str(e)}") from e

    async def del_application_attachment(self, application_id, body):
        try:
            url = f"{LKP_1C_URL}price/application/{application_id}/attachments"
            params = {}
            params = self._add_parameter("fileId", body.id, params)
            content = await self.__client1C.delete(url, params=params)
            self._validate(content)
            logger.info(f"Вложение успешно удалено: application_id={application_id}, file_id={body.id}")
        except Exception as e:
            logger.error(f"Ошибка при удалении вложения: {e}, application_id={application_id}, file_id={body.id}")
            raise ExternalServiceException(f"Ошибка удаления вложения: {str(e)}") from e

    async def get_wares_rules(self):
        try:
            url = f"{LKP_1C_URL}price/wares/rules"
            content = await self.__client1C.get(url, MethodResult.Data)
            self._validate(content)
            return content.get("data")
        except Exception as e:
            logger.error(f"Ошибка при получении правил товаров: {e}")
            raise ExternalServiceException(f"Ошибка получения правил товаров: {str(e)}") from e

    async def get_applications_statistics(self, supplier_id=None):
        try:
            url = f"{LKP_1C_URL}price/applicationsStatistics/{supplier_id}"
            content = await self.__client1C.get(url, MethodResult.Data)
            self._validate(content)
            return content.get("data")
        except Exception as e:
            logger.error(f"Ошибка при получении статистики заявок: {e}, supplier_id={supplier_id}")
            raise ExternalServiceException(f"Ошибка получения статистики заявок: {str(e)}") from e

    REQUIRED_COLUMNS = [
        "Полное наименование товара",
        "Штрихкод",
        "Базовая ед.измерения",
        "Цена с НДС без всех скидок",
        "при отгрузке транспортной компанией поставщика на РЦ Покупателя в Хабаровске",
        "Вложимость в единицу поставки базовых единиц",
        "Предлагаемая отсрочка платежа",
    ]

    @classmethod
    def validate_excel_from_base64(cls, base64_string: str) -> dict:
        """
        Валидация с улучшенным поиском подстрок
        """
        try:
            all_headers = cls._get_all_headers_from_base64(base64_string)
            missing_columns, found_columns = cls._check_with_substring_search(all_headers)

            return {
                "is_valid": len(missing_columns) == 0,
                "missing_columns": missing_columns,
                "found_columns": found_columns,
            }

        except Exception as e:
            return {"is_valid": False, "error": f"Ошибка обработки файла: {str(e)}"}

    @classmethod
    def _get_all_headers_from_base64(cls, base64_string: str) -> List[str]:
        """Получение всех заголовков из первых 25 строк"""
        try:
            if "," in base64_string:
                base64_string = base64_string.split(",", 1)[1]

            excel_bytes = base64.b64decode(base64_string)
            workbook = load_workbook(io.BytesIO(excel_bytes))
            worksheet = workbook.active

            all_headers = []
            for row_num in range(1, 26):  # Первые 25 строк
                for cell in worksheet[row_num]:
                    if cell.value and str(cell.value).strip():
                        all_headers.append(str(cell.value).strip())

            return all_headers

        except Exception as e:
            raise Exception(f"Ошибка чтения Excel файла: {str(e)}")

    @classmethod
    def _check_with_substring_search(cls, all_headers: List[str]) -> tuple[List[str], List[str]]:
        """Проверка с поиском подстрок"""
        missing_columns = []
        found_columns = []

        all_headers_lower = [header.lower() for header in all_headers]

        for required_column in cls.REQUIRED_COLUMNS:
            required_lower = required_column.lower()
            found = False

            for header_lower in all_headers_lower:
                if required_lower in header_lower:
                    found = True
                    found_columns.append(required_column)
                    break

            if not found:
                missing_columns.append(required_column)

        return missing_columns, found_columns

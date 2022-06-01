import abc
import datetime
import json

from typing import Optional, List
from core.srv.apps.price_change.exceptions import PriceChangeException
from core.srv.apps.price_change.schemas.data import WaresGroupsData, ApplicationsData
from core.srv.apps.price_change.service_v1 import AbstractPriceChange
from core.srv.config import LKP_1C_URL
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


class PriceChangeService(AbstractPriceChange):

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception(f'при получении данных произошла ошибка')

        if not isinstance(content, dict) and content.status_code == 400:
            raise PriceChangeException(*json.loads(content.body).get('messages'))

        if content.get('error'):
            raise PriceChangeException(*content.get('messages'))

    async def get_wares_groups(self, supplier_id=None, disabled=None):
        return [{
            "id": 0,
            "name": "Группа 1",
            "date": "2022-05-01"
        },{
            "id": 1,
            "name": "Группа 2",
            "date": "2022-05-02"
        },{
            "id": 2,
            "name": "Группа 3",
            "date": "2022-05-03"
        },{
            "id": 4,
            "name": "Группа 4",
            "date": "2022-05-03"
        },{
            "id": 5,
            "name": "Группа 5",
            "date": "2022-05-03"
        },{
            "id": 6,
            "name": "Группа 6",
            "date": "2022-05-03"
        },{
            "id": 7,
            "name": "Группа 7",
            "date": "2022-05-03"
        },{
            "id": 8,
            "name": "Группа 8",
            "date": "2022-05-03"
        },{
            "id": 9,
            "name": "Группа 9",
            "date": "2022-05-03"
        },{
            "id": 10,
            "name": "Группа 10",
            "date": "2022-05-03"
        },{
            "id": 11,
            "name": "Группа 11",
            "date": "2022-05-03"
        },{
            "id": 12,
            "name": "Группа 12",
            "date": "2022-05-03"
        },{
            "id": 13,
            "name": "Группа 13",
            "date": "2022-05-03"
        },{
            "id": 14,
            "name": "Группа 14",
            "date": "2022-05-03"
        },
        ]

    async def get_applications(self, supplier_id=None):
        return [{
            "id": 0,
            "name": "Группа 1",
            "number": "0002564",
            "date": "2022-06-01",
            "status": {"id": "Формирование", "value": "Формирование"},
        },{
            "id": 1,
            "name": "Группа 2",
            "number": "0002565",
            "date": "2022-06-02",
            "status": {"id": "Согласование завершено", "value": "Согласование завершено"},
        },{
            "id": 2,
            "name": "Группа 3",
            "number": "0002566",
            "date": "2022-06-03",
            "status": {"id": "Отклонена", "value": "Отклонена"},
        },{
            "id": 3,
            "name": "Группа 4",
            "number": "0002567",
            "date": "2022-06-03",
            "status": {"id": "Отклонена", "value": "Отклонена"},
        },{
            "id": 4,
            "name": "Группа 5",
            "number": "0002568",
            "date": "2022-06-02",
            "status": {"id": "Согласование завершено", "value": "Согласование завершено"},
        },{
            "id": 5,
            "name": "Группа 6",
            "number": "0002568",
            "date": "2022-06-02",
            "status": {"id": "Согласование завершено", "value": "Согласование завершено"},
        },{
            "id": 6,
            "name": "Группа 7",
            "number": "0002568",
            "date": "2022-06-02",
            "status": {"id": "Согласование завершено", "value": "Согласование завершено"},
        }
        ]

    async def get_excel(self, supplier_id=None, wares_group=None):
        return ''

    async def get_wares_group_list_wares(self, supplier_id=None, wares_group=None, activity=None):
        return [
            {
                "id":"1",
                "activity": True,
                "name": "Товар 1",
                "code": "1111",
                "producer": "Производитель 1",
                "commonPrice": {
                    "lastPrice": 15.1,
                    "lastDate": "2022-05-01",
                    "newPrice": None,
                    "comment": "",
                    "yearPrice": 20
                }
            },
            {
                "id":"2",
                "activity": True,
                "name": "Товар 2",
                "code": "1111",
                "producer": "Производитель 1",
                "commonPrice": {
                    "lastPrice": 15.1,
                    "lastDate": "2022-05-01",
                    "newPrice": None,
                    "comment": "",
                    "yearPrice": 20
                }
            },
            {
                "id":"3",
                "activity": True,
                "name": "Товар 3",
                "code": "1111",
                "producer": "Производитель 1",
                "commonPrice": {
                    "lastPrice": 15.1,
                    "lastDate": "2022-05-01",
                    "newPrice": None,
                    "comment": "",
                    "yearPrice": 20
                }
            },
            {
                "id":"4",
                "activity": True,
                "name": "Товар 4",
                "code": "1111",
                "producer": "Производитель 1",
                "commonPrice": {
                    "lastPrice": 15.1,
                    "lastDate": "2022-05-01",
                    "newPrice": None,
                    "comment": "",
                    "yearPrice": 20
                }
            },
            {
                "id":"5",
                "activity": True,
                "name": "Товар 5",
                "code": "1111",
                "producer": "Производитель 1",
                "commonPrice": {
                    "lastPrice": 15.1,
                    "lastDate": "2022-05-01",
                    "newPrice": None,
                    "comment": "",
                    "yearPrice": 20
                }
            },
            {
                "id":"6",
                "activity": False,
                "name": "Товар 6",
                "code": "1111",
                "producer": "Производитель 1",
                "commonPrice": {
                    "lastPrice": 15.1,
                    "lastDate": "2022-05-01",
                    "newPrice": None,
                    "comment": "",
                    "yearPrice": 20
                }
            },
        ]

    async def get_formats(self):
        return [
            {
                "id": "Вся сеть",
                "value": "Вся сеть"
            },
            {
                "id": "Близкий",
                "value": "Близкий"
            },
            {
                "id": "Раз-два",
                "value": "Раз-два"
            },
        ]

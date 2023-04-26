import abc
import datetime
import json

from typing import Optional, List
from core.api.apps.price_change.exceptions import PriceChangeException
from core.api.apps.price_change.schemas.data import WaresGroupsData, ApplicationsData, IdData
from core.api.apps.price_change.service_v1 import AbstractPriceChange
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
        }, {
            "id": 1,
            "name": "Группа 2",
            "date": "2022-05-02"
        }, {
            "id": 2,
            "name": "Группа 3",
            "date": "2022-05-03"
        }, {
            "id": 4,
            "name": "Группа 4",
            "date": "2022-05-03"
        }, {
            "id": 5,
            "name": "Группа 5",
            "date": "2022-05-03"
        }, {
            "id": 6,
            "name": "Группа 6",
            "date": "2022-05-03"
        }, {
            "id": 7,
            "name": "Группа 7",
            "date": "2022-05-03"
        }, {
            "id": 8,
            "name": "Группа 8",
            "date": "2022-05-03"
        }, {
            "id": 9,
            "name": "Группа 9",
            "date": "2022-05-03"
        }, {
            "id": 10,
            "name": "Группа 10",
            "date": "2022-05-03"
        }, {
            "id": 11,
            "name": "Группа 11",
            "date": "2022-05-03"
        }, {
            "id": 12,
            "name": "Группа 12",
            "date": "2022-05-03"
        }, {
            "id": 13,
            "name": "Группа 13",
            "date": "2022-05-03"
        }, {
            "id": 14,
            "name": "Группа 14",
            "date": "2022-05-03"
        },
        ]

    async def get_applications(self, supplier_id=None, application_id=None):
        return [{
            "id": 0,
            "name": "Группа 1",
            "number": "0002564",
            "date": "2022-06-01",
            "status": {"id": "Формирование", "value": "Формирование"},
        }, {
            "id": 1,
            "name": "Группа 2",
            "number": "0002565",
            "date": "2022-06-02",
            "status": {"id": "Согласование завершено", "value": "Согласование завершено"},
        }, {
            "id": 2,
            "name": "Группа 3",
            "number": "0002566",
            "date": "2022-06-03",
            "status": {"id": "Отклонена", "value": "Отклонена"},
        }, {
            "id": 3,
            "name": "Группа 4",
            "number": "0002567",
            "date": "2022-06-03",
            "status": {"id": "Отклонена", "value": "Отклонена"},
        }, {
            "id": 4,
            "name": "Группа 5",
            "number": "0002568",
            "date": "2022-06-02",
            "status": {"id": "Согласование завершено", "value": "Согласование завершено"},
        }, {
            "id": 5,
            "name": "Группа 6",
            "number": "0002568",
            "date": "2022-06-02",
            "status": {"id": "Согласование завершено", "value": "Согласование завершено"},
        }, {
            "id": 6,
            "name": "Группа 7",
            "number": "0002568",
            "date": "2022-06-02",
            "status": {"id": "Согласование завершено", "value": "Согласование завершено"},
        }
        ]

    async def get_excel(self, supplier_id=None, wares_group=None):
        return ''

    async def get_wares_group_list_wares(self, supplier_id=None, wares_group=None, activity=None, searched_wares=None):
        return [
            {
                "id": "1",
                "activity": True,
                "name": "Товар 1",
                "code": "1111",
                "producer": "Производитель 1",
                "regionsPrice": [
                    {
                        "id": "",
                        "value": "Общая цена",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                    {
                        "id": "1",
                        "value": "Хабаровск",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                ]
            },
            {
                "id": "2",
                "activity": True,
                "name": "Товар 2",
                "code": "1111",
                "producer": "Производитель 1",
                "regionsPrice": [
                    {
                        "id": "",
                        "value": "Общая цена",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                    {
                        "id": "1",
                        "value": "Хабаровск",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                ]
            },
            {
                "id": "3",
                "activity": True,
                "name": "Товар 2",
                "code": "1111",
                "producer": "Производитель 1",
                "regionsPrice": [
                    {
                        "id": "",
                        "value": "Общая цена",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                    {
                        "id": "1",
                        "value": "Хабаровск",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                ]
            },
            {
                "id": "4",
                "activity": True,
                "name": "Товар 2",
                "code": "1111",
                "producer": "Производитель 1",
                "regionsPrice": [
                    {
                        "id": "",
                        "value": "Общая цена",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                    {
                        "id": "1",
                        "value": "Хабаровск",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                ]
            },
            {
                "id": "5",
                "activity": True,
                "name": "Товар 2",
                "code": "1111",
                "producer": "Производитель 1",
                "regionsPrice": [
                    {
                        "id": "",
                        "value": "Общая цена",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                    {
                        "id": "1",
                        "value": "Хабаровск",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                ]
            },
            {
                "id": "6",
                "activity": True,
                "name": "Товар 2",
                "code": "1111",
                "producer": "Производитель 1",
                "regionsPrice": [
                    {
                        "id": "",
                        "value": "Общая цена",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                    {
                        "id": "1",
                        "value": "Хабаровск",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                ]
            },
            {
                "id": "7",
                "activity": True,
                "name": "Товар 2",
                "code": "1111",
                "producer": "Производитель 1",
                "regionsPrice": [
                    {
                        "id": "",
                        "value": "Общая цена",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                    {
                        "id": "1",
                        "value": "Хабаровск",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                ]
            },
            {
                "id": "8",
                "activity": True,
                "name": "Товар 2",
                "code": "1111",
                "producer": "Производитель 1",
                "regionsPrice": [
                    {
                        "id": "",
                        "value": "Общая цена",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                    {
                        "id": "1",
                        "value": "Хабаровск",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                ]
            },
            {
                "id": "9",
                "activity": True,
                "name": "Товар 2",
                "code": "1111",
                "producer": "Производитель 1",
                "regionsPrice": [
                    {
                        "id": "",
                        "value": "Общая цена",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                    {
                        "id": "1",
                        "value": "Хабаровск",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                ]
            },
            {
                "id": "10",
                "activity": True,
                "name": "Товар 2",
                "code": "1111",
                "producer": "Производитель 1",
                "regionsPrice": [
                    {
                        "id": "",
                        "value": "Общая цена",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                    {
                        "id": "1",
                        "value": "Хабаровск",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                ]
            },
            {
                "id": "11",
                "activity": True,
                "name": "Товар 2",
                "code": "1111",
                "producer": "Производитель 1",
                "regionsPrice": [
                    {
                        "id": "",
                        "value": "Общая цена",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                    {
                        "id": "1",
                        "value": "Хабаровск",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                ]
            }
        ]

    async def get_directions(self):
        return [
            {
                "id": "656516514651",
                "value": "Вся сеть"
            },
            {
                "id": "6546541651",
                "value": "Близкий"
            },
            {
                "id": "65165415151",
                "value": "Раз-два"
            },
        ]

    async def application_add(self, body):
        return IdData(id="test")

    async def application_chg(self, application_id, body):
        return IdData(id="test")

    async def get_wares_history(self, supplier_id=None, wares=None):
        return [
            {
                "id": "1",
                "period": "2022-05-01",
                "waresgroup": "101 Сегмент",
                "wares": "НАименование номенклатуры",
                "region": "Общая цена",
                "percent": 25,
                "price": 99,
            },
            {
                "id": "2",
                "period": "2022-05-05",
                "waresgroup": "100 Сегмент",
                "wares": "НАименование номенклатуры",
                "region": "Хабаровск",
                "percent": 35,
                "price": 199,
            },
            {
                "id": "3",
                "period": "2022-05-07",
                "waresgroup": "102 Сегмент",
                "wares": "НАименование номенклатуры",
                "region": "Комсомольск",
                "percent": 45,
                "price": 299,
            },
        ]

    async def get_application(self, application_id=None, activity=None, searched_wares=None):
        return {
            "id": "1",
            "number": "5151",
            "status": {"id": "1", "value": "Сформирована"},
            "base": {"id": "1", "value": "Заявка №1 от 10.10.2021"},
            "comment": "тестовый",
            "format": {"id": "6546541651", "value": "Близкий"},
            "waresGroup": {"id": "1", "value": "101 Сегмент"},
            "dateFrom": "2022-05-01",
            "waresList": [
                {
                    "id": "1",
                    "activity": True,
                    "changed": True,
                    "name": "Товар 1",
                    "code": "1111",
                    "producer": "Производитель 1",
                    "regionsPrice": [
                        {
                            "id": "",
                            "value": "Общая цена",
                            "lastPrice": 100,
                            "lastDate": "2022-05-01",
                            "newPrice": 200,
                            "comment": "testtest",
                            "yearPrice": 20
                        },
                        {
                            "id": "1",
                            "value": "Хабаровск",
                            "lastPrice": 83.29,
                            "lastDate": "2022-05-01",
                            "newPrice": None,
                            "comment": "",
                            "yearPrice": 20
                        },
                    ]
                },
                {
                    "id": "2",
                    "activity": True,
                    "changed": True,
                    "name": "Товар 2",
                    "code": "1111",
                    "producer": "Производитель 1",
                    "regionsPrice": [
                        {
                            "id": "",
                            "value": "Общая цена",
                            "lastPrice": 83.29,
                            "lastDate": "2022-05-01",
                            "newPrice": None,
                            "comment": "",
                            "yearPrice": 20,
                            "approval": [
                                {
                                    "position": "Менеджер ДТ",
                                    "comment": "",
                                    "approval": True
                                },
                                {
                                    "position": "Руководитель",
                                    "comment": "",
                                    "approval": True
                                },
                                {
                                    "position": "Директор",
                                    "comment": "не хочу",
                                    "approval": False
                                }
                            ]
                        },
                        {
                            "id": "1",
                            "value": "Хабаровск",
                            "lastPrice": 83.29,
                            "lastDate": "2022-05-01",
                            "newPrice": None,
                            "comment": "",
                            "yearPrice": 20,
                            "approval": [
                                {
                                    "position": "Менеджер ДТ",
                                    "comment": "",
                                    "approval": True
                                },
                                {
                                    "position": "Руководитель",
                                    "comment": "",
                                    "approval": False
                                },
                                {
                                    "position": "Директор",
                                    "comment": "не хочу Хабаровск",
                                    "approval": False
                                }
                            ]
                        },
                    ]
                },
            ]
        }

    async def get_wares_from_excel(self, supplier_id=None, wares_group=None, application_id=None, body=None):
        return [
            {
                "id": "1",
                "activity": True,
                "changed": True,
                "name": "Товар 1 excel",
                "code": "1111",
                "producer": "Производитель 1",
                "regionsPrice": [
                    {
                        "id": "",
                        "value": "Общая цена",
                        "lastPrice": 100,
                        "lastDate": "2022-05-01",
                        "newPrice": 500,
                        "comment": "testtest excel",
                        "yearPrice": 20
                    },
                    {
                        "id": "1",
                        "value": "Хабаровск",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                ]
            },
            {
                "id": "2",
                "activity": True,
                "changed": True,
                "name": "Товар 2 excel",
                "code": "1111",
                "producer": "Производитель 1",
                "regionsPrice": [
                    {
                        "id": "",
                        "value": "Общая цена",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                    {
                        "id": "1",
                        "value": "Хабаровск",
                        "lastPrice": 83.29,
                        "lastDate": "2022-05-01",
                        "newPrice": None,
                        "comment": "",
                        "yearPrice": 20
                    },
                ]
            },
        ]

    async def get_excel_application(self, application_id=None):
        return ''

    async def application_re_approve(self, application_id=None, user_uuid=None):
        print('')

    async def application_send_to_approve(self, application_id=None, user_uuid=None):
        print('')

    async def application_cancel_formation(self, application_id=None, user_uuid=None):
        print('')

    async def get_application_attachments(self, application_id=None, file_id=None):
        return [{
            "id": "2",
            "name": "Файл 1",
            "date": "09.08.2022 20:20:13",
            "author": "Автор 1",
        }]

    async def post_application_attachment(self, application_id, body):
        return IdData(id="444")

    async def del_application_attachment(self, application_id=None, file_id=None):
        print('')

    async def get_wares_rules(self):
        return {
            "inflation": 15,
            "day": 30
        }

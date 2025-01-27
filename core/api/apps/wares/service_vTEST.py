import json

from core.api.apps.wares.exceptions import WaresException
from core.api.apps.wares.service_v1 import AbstractWares


class WaresServiceTEST(AbstractWares):

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception("при получении данных произошла ошибка")

        if not isinstance(content, dict) and content.status_code == 400:
            raise WaresException(*json.loads(content.body).get("messages"))

        if content.get("error"):
            raise WaresException(*content.get("messages"))

    async def get_applications(self, supplier_id=None, wares_group=None, author_me=None, date_from=None, date_to=None):
        return [
            {
                "id": "kjnjksngvjkgdnl",
                "name": "Сухари",
                "date": "2022-05-01",
                "number": "000055454",
                "supplier": {"id": "0", "value": "Поставщик 1"},
                "author": {"id": "0", "value": "Автор1"},
                "status": {"id": "0", "value": "Новые", "orderNumber": 1},
            },
            {
                "id": "askjrnhvajksnvfkj",
                "name": "Пюре",
                "date": "2022-05-03",
                "number": "000055456",
                "supplier": {"id": "0", "value": "Поставщик 1"},
                "author": {"id": "0", "value": "Автор1"},
                "status": {"id": "0", "value": "Новые", "orderNumber": 1},
            },
            {
                "id": "ndsgljvgndlvngal",
                "name": "Пюре",
                "date": "2022-05-03",
                "number": "000055457",
                "supplier": {"id": "0", "value": "Поставщик 1"},
                "author": {"id": "0", "value": "Автор1"},
                "status": {"id": "1", "value": "На согласовании", "orderNumber": 2},
            },
            {
                "id": "ajdfngbjks",
                "name": "Пюре 2 ",
                "date": "2022-05-03",
                "number": "000055458",
                "supplier": {"id": "0", "value": "Поставщик 1"},
                "author": {"id": "0", "value": "Автор1"},
                "status": {"id": "1", "value": "Закрытые", "orderNumber": 3},
            },
            {
                "id": "ajdfndfhbzgbjks",
                "name": "Пюре 2 ",
                "date": "2022-05-03",
                "number": "000055458",
                "supplier": {"id": "0", "value": "Поставщик 1"},
                "author": {"id": "0", "value": "Автор1"},
                "status": {"id": "1", "value": "Закрытые", "orderNumber": 3},
            },
            {
                "id": "ajdfhadhngbjks",
                "name": "Пюре 2 ",
                "date": "2022-05-03",
                "number": "000055458",
                "supplier": {"id": "0", "value": "Поставщик 1"},
                "author": {"id": "0", "value": "Автор1"},
                "status": {"id": "1", "value": "Закрытые", "orderNumber": 3},
            },
            {
                "id": "ajdfngyerbjks",
                "name": "Пюре 2 ",
                "date": "2022-05-03",
                "number": "000055458",
                "supplier": {"id": "0", "value": "Поставщик 1"},
                "author": {"id": "0", "value": "Автор1"},
                "status": {"id": "1", "value": "Закрытые", "orderNumber": 3},
            },
            {
                "id": "ajdfnghetbjks",
                "name": "Пюре 2 ",
                "date": "2022-05-03",
                "number": "000055458",
                "supplier": {"id": "0", "value": "Поставщик 1"},
                "author": {"id": "0", "value": "Автор1"},
                "status": {"id": "1", "value": "Закрытые", "orderNumber": 3},
            },
            {
                "id": "ajdfngwurthbjks",
                "name": "Пюре 2 ",
                "date": "2022-05-03",
                "number": "000055458",
                "supplier": {"id": "0", "value": "Поставщик 1"},
                "author": {"id": "0", "value": "Автор1"},
                "status": {"id": "1", "value": "Закрытые", "orderNumber": 3},
            },
            {
                "id": "ajdfngbjkkjhks",
                "name": "Пюре 2 ",
                "date": "2022-05-03",
                "number": "000055458",
                "supplier": {"id": "0", "value": "Поставщик 1"},
                "author": {"id": "0", "value": "Автор1"},
                "status": {"id": "1", "value": "Закрытые", "orderNumber": 3},
            },
            {
                "id": "ajdfngbjrtgyhks",
                "name": "Пюре 2 ",
                "date": "2022-05-03",
                "number": "000055458",
                "supplier": {"id": "0", "value": "Поставщик 1"},
                "author": {"id": "0", "value": "Автор1"},
                "status": {"id": "1", "value": "Закрытые", "orderNumber": 3},
            },
            {
                "id": "ajdfngwertbjks",
                "name": "Пюре 2 ",
                "date": "2022-05-03",
                "number": "000055458",
                "supplier": {"id": "0", "value": "Поставщик 1"},
                "author": {"id": "0", "value": "Автор1"},
                "status": {"id": "1", "value": "Закрытые", "orderNumber": 3},
            },
            {
                "id": "ajdfngbjwertyks",
                "name": "Пюре 2 ",
                "date": "2022-05-03",
                "number": "000055458",
                "supplier": {"id": "0", "value": "Поставщик 1"},
                "author": {"id": "0", "value": "Автор1"},
                "status": {"id": "1", "value": "Закрытые", "orderNumber": 3},
            },
            {
                "id": "ajdfngboiuytjks",
                "name": "Пюре 2 ",
                "date": "2022-05-03",
                "number": "000055458",
                "supplier": {"id": "0", "value": "Поставщик 1"},
                "author": {"id": "0", "value": "Автор1"},
                "status": {"id": "1", "value": "Закрытые", "orderNumber": 3},
            },
            {
                "id": "ajdfnwertgbjks",
                "name": "Пюре 2 ",
                "date": "2022-05-03",
                "number": "000055458",
                "supplier": {"id": "0", "value": "Поставщик 1"},
                "author": {"id": "0", "value": "Автор1"},
                "status": {"id": "1", "value": "Закрытые", "orderNumber": 3},
            },
            {
                "id": "ajdfnqewretgbjks",
                "name": "Пюре 2 ",
                "date": "2022-05-03",
                "number": "000055458",
                "supplier": {"id": "0", "value": "Поставщик 1"},
                "author": {"id": "0", "value": "Автор1"},
                "status": {"id": "1", "value": "Закрытые", "orderNumber": 3},
            },
        ]

    async def get_wares_groups(self, supplier_id):
        return [
            {"id": "1", "value": "Группа 1"},
            {"id": "2", "value": "Группа 2"},
            {"id": "3", "value": "Группа 3"},
            {"id": "4", "value": "Группа 4"},
            {"id": "5", "value": "Группа 5"},
            {"id": "6", "value": "Группа 6"},
        ]

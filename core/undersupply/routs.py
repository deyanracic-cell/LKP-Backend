from datetime import date
from fastapi import APIRouter, Request
from core.srv.config import HEADERS, LKP_1C_URL
from core.srv.func.func import get_user, request_to_1c, request_post_to_1c
import json
from fastapi.responses import JSONResponse

router = APIRouter()


def mock():
    return '''
    {
        "error": 0,
        "messages": [],
        "data": [
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Аквафумигатор Раптор Система ликвидации насекомых"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2172.54
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2172.54
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 253904
                },
                "vendoreCode": {
                    "id": "",
                    "value": "Aq0001"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Юпеко (моль,тараканы)"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017090"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Подвеска от моли Раптор Лаванда подвеска картон"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1011.84
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1011.84
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 187671
                },
                "vendoreCode": {
                    "id": "",
                    "value": "ST1012"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Юпеко (моль,тараканы)"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017090"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Супер-клей 3г+Праймер 3мл в шоу-боксе Контакт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 20
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1264.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 20
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1264.4
                },
                "segment": {
                    "id": "",
                    "value": "345 ТОВАРЫ ДЛЯ МЕЛКОГО РЕМОНТА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 231205
                },
                "vendoreCode": {
                    "id": "",
                    "value": "12157"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Росэл"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017091"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Лампа РЕКОРД э/сбер спираль 15Вт Е27 х/св"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 50
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5059
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 50
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5059
                },
                "segment": {
                    "id": "",
                    "value": "320 ЭЛЕКТРОТОВАРЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 291991
                },
                "vendoreCode": {
                    "id": "",
                    "value": "21 414"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Росэл (электролампы)"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017092"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Лампа РЕКОРД э/сбер спираль 20Вт Е27 т/св"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 50
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5730
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 50
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5730
                },
                "segment": {
                    "id": "",
                    "value": "320 ЭЛЕКТРОТОВАРЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 291992
                },
                "vendoreCode": {
                    "id": "",
                    "value": "21233"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Росэл (электролампы)"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017092"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Лампа РЕКОРД э/сбер спираль 25Вт Е27 х/св"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 25
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3266.75
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 25
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3266.75
                },
                "segment": {
                    "id": "",
                    "value": "320 ЭЛЕКТРОТОВАРЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 291995
                },
                "vendoreCode": {
                    "id": "",
                    "value": "21 876"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Росэл (электролампы)"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017092"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Элемент питания Duracell Basic ААА 1.5V LR03 2шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 60
                },
                "sumOrdered": {
                    "id": "",
                    "value": 4123.2
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 60
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 4123.2
                },
                "segment": {
                    "id": "",
                    "value": "320 ЭЛЕКТРОТОВАРЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 15352
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81484984"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Дюраселл"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017093"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Элемент питания Duracell Turbo АА 1.5V LR6 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 60
                },
                "sumOrdered": {
                    "id": "",
                    "value": 10397.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 60
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 10397.4
                },
                "segment": {
                    "id": "",
                    "value": "320 ЭЛЕКТРОТОВАРЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 15361
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81480368"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Дюраселл"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017093"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Элемент питания Duracell Turbo ААА 1.5V LR03 2шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 60
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5790
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 60
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5790
                },
                "segment": {
                    "id": "",
                    "value": "320 ЭЛЕКТРОТОВАРЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 15362
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Дюраселл"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017093"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Элемент питания Duracell Turbo АА 1.5V LR6 2шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 60
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5790
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 60
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5790
                },
                "segment": {
                    "id": "",
                    "value": "320 ЭЛЕКТРОТОВАРЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 15363
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81480365"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Дюраселл"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017093"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Элемент питания Duracell Basic ААА 1.5V LR03 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 150
                },
                "sumOrdered": {
                    "id": "",
                    "value": 18349.5
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 150
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 18349.5
                },
                "segment": {
                    "id": "",
                    "value": "320 ЭЛЕКТРОТОВАРЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 15366
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81480363"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Дюраселл"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017093"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Элемент питания Duracell 2032 3V 1шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 120
                },
                "sumOrdered": {
                    "id": "",
                    "value": 9892.8
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 120
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 9892.8
                },
                "segment": {
                    "id": "",
                    "value": "320 ЭЛЕКТРОТОВАРЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 250998
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Дюраселл"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017093"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Элемент питания Duracell Turbo ААА 1.5V LR03 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 40
                },
                "sumOrdered": {
                    "id": "",
                    "value": 6931.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 40
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 6931.6
                },
                "segment": {
                    "id": "",
                    "value": "320 ЭЛЕКТРОТОВАРЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 80314
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81480378"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Дюраселл"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017093"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Мусс д/вол Wellaflex Мгновенный объем 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1010.88
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1010.88
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 303790
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Коти"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017094"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Средство д/посуды Миф Бальзам Лаванда 500мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 44
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1762.2
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 44
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1762.2
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 153628
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017095"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Tide Альпийская свежесть авт 1,5кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1245.1
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1245.1
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 174367
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017095"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Подгузники Pampers Premium Care Mini 3-6кг 22шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1610.16
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1610.16
                },
                "segment": {
                    "id": "",
                    "value": "290 ПРЕДМЕТЫ УХОДА ЗА ДЕТЬМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 305685
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81532765"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017095"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Средство д/стир Миф 3в1 Морозная свежесть 1,56л"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2429.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2429.4
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 315431
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81572935"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017095"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Tide д/чувст кожи дет авт 400г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 22
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1067.44
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 22
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1067.44
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 239747
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017095"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Гель капсулы Ariel 3в1 Горный родник авт 15шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1406.64
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1406.64
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 253207
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017095"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Салфетки влаж Pampers Baby Fresh с/бл 64шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1103.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1103.4
                },
                "segment": {
                    "id": "",
                    "value": "290 ПРЕДМЕТЫ УХОДА ЗА ДЕТЬМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 248695
                },
                "vendoreCode": {
                    "id": "",
                    "value": "4 015 400 439 110"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017095"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Трусики Pampers Pants Maxi 9-14 кг 52шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 2
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2130.98
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 2
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2130.98
                },
                "segment": {
                    "id": "",
                    "value": "290 ПРЕДМЕТЫ УХОДА ЗА ДЕТЬМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 279539
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017095"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф 3в1 Свежесть долины роз авт 4кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 4
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1349.68
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 4
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1349.68
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 147597
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017095"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "З/паста Oral B Pro Expert Stages Фрукт взрыв 75мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3404.64
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3404.64
                },
                "segment": {
                    "id": "",
                    "value": "290 ПРЕДМЕТЫ УХОДА ЗА ДЕТЬМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 322087
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81552605"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017095"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Средство д/посуды Миф Алоэ вера 500мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 88
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2466.64
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 88
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2466.64
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 133980
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017095"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф Морозная свежесть руч 900г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 775.1
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 775.1
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 12979
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017095"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф 3в1 Свежий цвет авт 400г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 44
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1738.88
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 44
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1738.88
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 12984
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017095"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф 3в1 Свежий цвет авт 4кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 20
                },
                "sumOrdered": {
                    "id": "",
                    "value": 6748.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 20
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 6748.4
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13018
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017095"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок Tide Альпийская свежесть руч стирка 400г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 22
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1091.86
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 22
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1091.86
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13060
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017095"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Naturella Ultra Normal Duo 20шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 60
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5339.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 60
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5339.4
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14123
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83717765"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Naturella Ultra Normal Single 10шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 72
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3497.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 72
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3497.76
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14124
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83719089"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Discreet Water Lily Multiform 20шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 36
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1290.24
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 36
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1290.24
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14158
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83728252"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Discreet WaterLily Multiform 60шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 8
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1044.48
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 8
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1044.48
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14164
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83733789"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Naturella Ultra Night Duo 14шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2135.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2135.76
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 237034
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол муж Head&Shoulders Освежающий 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1651.8
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1651.8
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 18817
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол Head&Shoulders 2в1 Основн уход 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2867.52
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2867.52
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 18819
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол муж Head&Shoulders Энер океана 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1433.7
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1433.7
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 18821
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81081588"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол Head&Shoulders 2в1 Основн уход 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 36
                },
                "sumOrdered": {
                    "id": "",
                    "value": 4955.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 36
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 4955.4
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 18823
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол Head&Shoulders Основной уход 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2150.64
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2150.64
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 18840
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81081581"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол Pantene Дополнительный объем 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 943.68
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 943.68
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 18924
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81324669"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол Pantene 2в1 Густые и крепкие 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 943.68
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 943.68
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 18933
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81471392"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол Wella ProColor Уход за цветом 500мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1318.32
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1318.32
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 176350
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81257114/81361863"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Бальзам д/вол Wella Volume Востанов и защита 500мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2636.64
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2636.64
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 176356
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81257119"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол муж Head&Shoulders Old Spice 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2867.52
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2867.52
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 278646
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Discreet Deo Water Lily 100шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2100.9
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2100.9
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 125475
                },
                "vendoreCode": {
                    "id": "",
                    "value": "112"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Бальзам д/вол Pantene Укрепление и блеск 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 943.68
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 943.68
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 315687
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 325 072"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Бальзам д/вол Pantene Дополнительный объем 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 943.68
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 943.68
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 174380
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81238361/81387359"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол Pantene Густые и крепкие 250мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 861.42
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 861.42
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 135280
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81237756/81271391"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017096"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Станок д/брит Gillette Mach3+1кас"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 18
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5535
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 18
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5535
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 174397
                },
                "vendoreCode": {
                    "id": "",
                    "value": "80227723"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Набор Old Spice Wolfthorn Део спрей+Гель д/душа "
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1903.2
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1903.2
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 334830
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 579 547"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Набор Pantene Шампунь Густые и крепкие+Бальзам"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1401.36
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1401.36
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 335194
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 603 175"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Набор Old Spice Антиперспир стик+Гель д/душа"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1903.2
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1903.2
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 335197
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 579 541"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "З/паста BlendAMed Анти Кариес Свежесть 50мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 60
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2062.8
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 60
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2062.8
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 130760
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81400005"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Станок д/брит Simply Venus oднораз 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 4079.28
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 4079.28
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 361127
                },
                "vendoreCode": {
                    "id": "",
                    "value": "80 245 042"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "З/паста BlendAMed 3D White Арктич свежесть 100мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1908.72
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1908.72
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 247359
                },
                "vendoreCode": {
                    "id": "",
                    "value": "5410076475834"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "З/паста BlendAMed Анти Кариес Свежесть 100мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 72
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3703.68
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 72
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3703.68
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 247360
                },
                "vendoreCode": {
                    "id": "",
                    "value": "5011321931688"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Набор Gillette Пена д/бр 250мл+Шамп 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2819.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2819.4
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 382992
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81652320"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Набор Gillette Mach3 Станок+Гель д/брит 75мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 8
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3094.08
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 8
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3094.08
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 382993
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81622809"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Набор Gillette Mach3 Станок+2 кас+Гель д/бр+Футляр"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3616.38
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3616.38
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 382995
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81622860"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Fusion 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 20
                },
                "sumOrdered": {
                    "id": "",
                    "value": 14472
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 20
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 14472
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 116864
                },
                "vendoreCode": {
                    "id": "",
                    "value": "75048930"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Fusion Power 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 10617.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 10617.6
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 116865
                },
                "vendoreCode": {
                    "id": "",
                    "value": "75048873"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Fusion Proglide 2шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 40
                },
                "sumOrdered": {
                    "id": "",
                    "value": 18892.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 40
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 18892.4
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 187114
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Fusion Proglide 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 40
                },
                "sumOrdered": {
                    "id": "",
                    "value": 34179.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 40
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 34179.6
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 187116
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Мыло Safeguard Классическое антибакт 90г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 72
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2471.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 72
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2471.76
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 16750
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81143626"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Mach3 Turbo 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 6765.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 6765.6
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17480
                },
                "vendoreCode": {
                    "id": "",
                    "value": "75069058"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Mach3 2шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 40
                },
                "sumOrdered": {
                    "id": "",
                    "value": 12435.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 40
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 12435.6
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17481
                },
                "vendoreCode": {
                    "id": "",
                    "value": "GIN 530389           "
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Станок д/брит Gillette BlueII Plus однораз 5шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 48
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5497.44
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 48
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5497.44
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17507
                },
                "vendoreCode": {
                    "id": "",
                    "value": "75015011"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Mach3 Turbo 8шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 12020.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 12020.6
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 134073
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81251169"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "Станок д/брит Gillette ProGlide Flexball+2кас"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 8830.32
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 8830.32
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 292784
                },
                "vendoreCode": {
                    "id": "",
                    "value": "7 702 018 388 677"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "З/нить Oral-B EssentialFloss невощеная 50м"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2031.84
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2031.84
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14568
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81561799"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 06 (ул.Батуевская ветка, 20, г. Хабаровск)"
                },
                "item": {
                    "id": "",
                    "value": "З/паста BlendAMed Комплекс 7 Свежесть трав 100мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2261.28
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2261.28
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13805
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81577659"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALB00017097"
                },
                "orderDate": {
                    "id": "",
                    "value": "28.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "01.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": ""
                },
                "numberTTN": {
                    "id": "",
                    "value": ""
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Ложка д/обуви Salton Большая Металлическая"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 865.98
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 865.98
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 20295
                },
                "vendoreCode": {
                    "id": "",
                    "value": "5050"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Юпеко (средства для обуви)"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011124"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098330"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Крем Salton Норк масло Черный туба 75мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1134.48
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1134.48
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 20333
                },
                "vendoreCode": {
                    "id": "",
                    "value": "4975/18"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Юпеко (средства для обуви)"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011124"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098330"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Губка д/обуви Salton Волна д/гл кожи Черный"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 18
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1304.64
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 18
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1304.64
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 136618
                },
                "vendoreCode": {
                    "id": "",
                    "value": "47785016"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Юпеко (средства для обуви)"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011124"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098330"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Крем Salton д/глад кожи Черный 50мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 548.52
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 548.52
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 218973
                },
                "vendoreCode": {
                    "id": "",
                    "value": "4650/18"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Юпеко (средства для обуви)"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011124"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098330"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Защита от/воды Salton д/кожи/ткани 250мл+50мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2139.48
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2139.48
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 80584
                },
                "vendoreCode": {
                    "id": "",
                    "value": "40250"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Юпеко (средства для обуви)"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011124"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098330"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Набор Pantene Шампунь Густые и крепкие+Бальзам"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5605.44
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5605.44
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 335194
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 603 175"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Набор Gillette Пена д/бр 250мл+Шамп 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5638.8
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5638.8
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 382992
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81652320"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Набор Gillette Mach3 Станок+Гель д/брит 75мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 8
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3094.08
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 8
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3094.08
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 382993
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81622809"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "З/паста BlendAMed Анти Кариес Свежесть 100мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1234.56
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1234.56
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 247360
                },
                "vendoreCode": {
                    "id": "",
                    "value": "5011321931688"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станок Gillette BlueII Maximum однораз 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3168.24
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3168.24
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 361089
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 237 858"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станок д/брит Simply Venus oднораз 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2039.64
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2039.64
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 361127
                },
                "vendoreCode": {
                    "id": "",
                    "value": "80 245 042"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Fusion 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 7236
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 7236
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 116864
                },
                "vendoreCode": {
                    "id": "",
                    "value": "75048930"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Fusion Power 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 10617.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 10617.6
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 116865
                },
                "vendoreCode": {
                    "id": "",
                    "value": "75048873"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Fusion Power 2шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5872.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5872.4
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 116867
                },
                "vendoreCode": {
                    "id": "",
                    "value": "75048828"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Мыло Safeguard Классическое антибакт 90г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 72
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2471.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 72
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2471.76
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 16750
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81143626"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Пена д/брит Gillette Sensitive д/чувс/кожи 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 36
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3763.44
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 36
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3763.44
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17392
                },
                "vendoreCode": {
                    "id": "",
                    "value": "75059537"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Гель п/бритья Gillette Series д/чувс/кожи 75мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1254.36
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1254.36
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17417
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81509846"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Mach3 2шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 50
                },
                "sumOrdered": {
                    "id": "",
                    "value": 15544.5
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 50
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 15544.5
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17481
                },
                "vendoreCode": {
                    "id": "",
                    "value": "GIN 530389           "
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станки д/брит Gillette BlueII Plus однораз 5шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3532.56
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3532.56
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17494
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станки д/брит Gillette Satin Care однораз 2шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 144
                },
                "sumOrdered": {
                    "id": "",
                    "value": 11216.16
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 144
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 11216.16
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17526
                },
                "vendoreCode": {
                    "id": "",
                    "value": "75053987"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станки д/брит Gillette BlueII однораз 5шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 72
                },
                "sumOrdered": {
                    "id": "",
                    "value": 7146.72
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 72
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 7146.72
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17537
                },
                "vendoreCode": {
                    "id": "",
                    "value": "13277459"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станок д/брит Gillette ProGlide Flexball+2кас"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 4415.16
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 4415.16
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 292784
                },
                "vendoreCode": {
                    "id": "",
                    "value": "7 702 018 388 677"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Гель д/брит Satin Care Авокадо 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1491.66
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1491.66
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 143526
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Mach3 8шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 9948.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 9948.6
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 134072
                },
                "vendoreCode": {
                    "id": "",
                    "value": "80227853"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011125"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098336"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Naturella Camomile Plus Trio 58шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1057.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1057.6
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 302004
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Naturella Ultra Night Duo 14шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 36
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3203.64
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 36
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3203.64
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 237034
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол муж Head&Shoulders Освежающий 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 825.9
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 825.9
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 18817
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол Head&Shoulders Д/чувств кожи 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1433.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1433.76
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 18835
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81081589"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол Head&Shoulders Основной уход 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 18
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3225.96
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 18
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3225.96
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 18840
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81081581"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Naturella Camomile Normal 60шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 15
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1586.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 15
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1586.4
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14120
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83713249"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Naturella Camomile Normal 20шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 54
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2619
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 54
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2619
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14122
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83725606"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Naturella Ultra Normal Duo 20шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 72
                },
                "sumOrdered": {
                    "id": "",
                    "value": 6407.28
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 72
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 6407.28
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14123
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83717765"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Always Ultra Normal Plus Single 10шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 32
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2318.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 32
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2318.4
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14131
                },
                "vendoreCode": {
                    "id": "",
                    "value": "100"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Always Ultra Super Plus Single 8шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 20
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1449
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 20
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1449
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14132
                },
                "vendoreCode": {
                    "id": "",
                    "value": "4015400041788"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Always Ultra Night Single 7шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1738.8
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1738.8
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14133
                },
                "vendoreCode": {
                    "id": "",
                    "value": "36535"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Always Ultra Super Plus Duo 16шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 16
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2245.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 16
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2245.76
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14136
                },
                "vendoreCode": {
                    "id": "",
                    "value": "4015400041801"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Discreet Water Lily Multiform 20шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 36
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1290.24
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 36
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1290.24
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14158
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83728252"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Discreet WaterLily Multiform 60шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 8
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1044.48
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 8
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1044.48
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14164
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83733789"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Naturella Ultra Maxi Duo 16шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 32
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2847.68
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 32
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2847.68
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 94495
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Discreet Deo Spring Breeze 60шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 8
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1044.48
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 8
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1044.48
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 89389
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83733788"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Тампоны Tampax Compak Regular Duo 16шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 877.2
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 877.2
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 89391
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83730738"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Маска д/вол Pantene  Интенсивное Восcтанов 300мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1698.54
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1698.54
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 375824
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Маска д/вол Pantene   Увлажнение/восстановл 300мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 1
                },
                "sumOrdered": {
                    "id": "",
                    "value": 283.09
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 1
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 283.09
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 375825
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Naturella Camomile Normal 100шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 20
                },
                "sumOrdered": {
                    "id": "",
                    "value": 4272.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 20
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 4272.6
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 129842
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83713264"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Always Ultra Normal Plus Duo 20шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 16
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2245.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 16
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2245.76
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 183361
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол Wella ProColor Уход за цветом 500мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1318.32
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1318.32
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 176350
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81257114/81361863"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Naturella Classic Basic Normal 9шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 48
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1834.56
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 48
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1834.56
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 335779
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83 733 537"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Naturella Classic Basic Maxi 8шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 458.64
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 458.64
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 335781
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83 733 538"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Тампоны Tampax Compak Super Plus Duo апплик 16шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 877.2
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 877.2
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 226383
                },
                "vendoreCode": {
                    "id": "",
                    "value": "50"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Discreet  Deo Water Lily Plus 50шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1305.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1305.6
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 375942
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011126"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098332"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Набор Pantene Шампунь Доп объем+Бальзам-пенка"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1622.64
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1622.64
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 383864
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81657701"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011127"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098333"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Средство чист д/пола Mr.Proper Горный ручей 750мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 14
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1603.7
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 14
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1603.7
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 229294
                },
                "vendoreCode": {
                    "id": "",
                    "value": "50"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011128"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098334"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кондиционер Lenor Жемчужный пион 930мл конц"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1143.48
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1143.48
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 326449
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81564927"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011128"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098334"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Гель капсулы Tide Альпийская свежесть авт 30шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 3
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1955.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 3
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1955.4
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 327531
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81564575"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011128"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098334"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф 3в1 Свежесть долины роз авт 4кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 4
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1349.68
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 4
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1349.68
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 147597
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011128"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098334"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Tide д/чувст кожи дет авт 2,4кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1590.72
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1590.72
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 239748
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011128"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098334"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кондиционер Lenor Аметист и цвет букет 1.8л конц"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1548.18
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1548.18
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 334375
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 524 380"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011128"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098334"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф 3в1 Свежесть мимозы авт 4кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 4049.04
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 4049.04
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 333137
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81586301"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011128"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098334"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кондиционер Lenor Миндальное Масло д/чувст кожи 1л"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1815
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1815
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 301311
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011128"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098334"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф Морозная свежесть руч 900г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 30
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2325.3
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 30
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2325.3
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 12979
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011128"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098334"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф 3в1 Свежий цвет авт 4кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 4049.04
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 4049.04
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13018
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011128"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098334"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Средство моющ д/пола/стен Mr.Proper Лимон 750мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 14
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1603.7
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 14
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1603.7
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13296
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011128"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098334"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Лак д/вол Wellaflex Сильная фиксация б/зап 250мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2021.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2021.76
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 128427
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81270361"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Коти"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011129"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098335"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Лак д/вол Wellaflex Экстра сильная фикс 250мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1010.88
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1010.88
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 19335
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81422407"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Коти"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011129"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098335"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Пена д/вол Wellaflex Блеск и фиксация 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2021.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2021.76
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 19346
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Коти"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011129"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098335"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Пена д/вол Wellaflex Объем до 2х дней 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2021.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2021.76
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 19349
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81306321/81090007"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Коти"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011129"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098335"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Лак д/вол Wellaflex Объем эк/сильная фикс 250мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2021.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2021.76
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 19350
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Коти"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011129"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098335"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Мусс д/вол Wellaflex Мгновенный объем 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1010.88
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1010.88
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 303790
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Коти"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011129"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098335"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Спрей д/вол Wellaflex Стиль и термозащита 150мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2215.44
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2215.44
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 272876
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Коти"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011129"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098335"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Лак д/вол Wellaflex Блеск с/сил фикс 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1322.04
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1322.04
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 174386
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81255245"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Коти"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011129"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098335"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок чист Comet Океан дезинфиц 475г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 40
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1716
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 40
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1716
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 269077
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Fater"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011130"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098331"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 10 (ул.Советская, 58, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок чист Comet Лимон с хлоринолом 475г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 40
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1716
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 40
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1716
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 185137
                },
                "vendoreCode": {
                    "id": "",
                    "value": "8685951"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Fater"
                },
                "orderNumber": {
                    "id": "",
                    "value": "ALE00011130"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098331"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок чист Comet Лимон с хлоринолом 475г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 40
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1716
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 40
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1716
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 185137
                },
                "vendoreCode": {
                    "id": "",
                    "value": "8685951"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Fater"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010277"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098371"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок чист Comet Океан дезинфиц 475г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 20
                },
                "sumOrdered": {
                    "id": "",
                    "value": 858
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 20
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 858
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 269077
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Fater"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010277"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098371"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Отбеливатель АС Гель авт 1л"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 18
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1411.38
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 18
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1411.38
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13191
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Fater"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010277"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098371"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Пятновыводитель АС Oxi Magic 200г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 26
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1144
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 26
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1144
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13192
                },
                "vendoreCode": {
                    "id": "",
                    "value": "5413149095397"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Fater"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010277"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098371"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Средство чист Шуманит д/плит/кастрюль 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 6468
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 6468
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 355698
                },
                "vendoreCode": {
                    "id": "",
                    "value": "K-208559-0"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Баги (BAGI Professional Produc"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010278"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098370"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Лак д/вол Wellaflex Сильная фиксация б/зап 250мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1010.88
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1010.88
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 128427
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81270361"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Коти"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010279"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098373"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Пена д/вол Wellaflex Объем до 2х дней 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1010.88
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1010.88
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 19349
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81306321/81090007"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Коти"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010279"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098373"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Мусс д/вол Wellaflex Мгновенный объем 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2021.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2021.76
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 303790
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Коти"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010279"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098373"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Спрей д/вол Wellaflex Стиль и термозащита 150мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1107.72
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1107.72
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 272876
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Коти"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010279"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098373"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Лак д/вол Wellaflex Блеск с/сил фикс 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1322.04
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1322.04
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 174386
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81255245"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Коти"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010279"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098373"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станок д/брит Gillette Mach3+1кас"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1845
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1845
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 174397
                },
                "vendoreCode": {
                    "id": "",
                    "value": "80227723"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Набор Pantene Шампунь Густые и крепкие+Бальзам"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2802.72
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2802.72
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 335194
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 603 175"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станок д/брит Gillette Fusion Proshield Chill+1кас"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3919.68
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3919.68
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 375704
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станок д/брит Gillette Blue3 однораз 3шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2847.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2847.6
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 306748
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 477 101"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Дезодорант стик Old Spice Lagoon 50мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2036.04
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2036.04
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 292601
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Fusion 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 20
                },
                "sumOrdered": {
                    "id": "",
                    "value": 14472
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 20
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 14472
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 116864
                },
                "vendoreCode": {
                    "id": "",
                    "value": "75048930"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Fusion 2шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 30
                },
                "sumOrdered": {
                    "id": "",
                    "value": 12060
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 30
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 12060
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 116866
                },
                "vendoreCode": {
                    "id": "",
                    "value": "75048932"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Fusion Power 2шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5872.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5872.4
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 116867
                },
                "vendoreCode": {
                    "id": "",
                    "value": "75048828"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Набор Gillette Пена д/бр 250мл+Шамп 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2819.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2819.4
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 382992
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81652320"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Набор Gillette Mach3 Станок+Гель д/брит 75мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 8
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3094.08
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 8
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3094.08
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 382993
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81622809"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станок Gillette BlueII Maximum однораз 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 60
                },
                "sumOrdered": {
                    "id": "",
                    "value": 7920.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 60
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 7920.6
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 361089
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 237 858"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станок д/брит Simply Venus oднораз 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2039.64
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2039.64
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 361127
                },
                "vendoreCode": {
                    "id": "",
                    "value": "80 245 042"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Мыло Safeguard Классическое антибакт 5х75г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 16
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1828.64
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 16
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1828.64
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 172205
                },
                "vendoreCode": {
                    "id": "",
                    "value": "346884"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станок д/брит Gillette однораз 10шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 96
                },
                "sumOrdered": {
                    "id": "",
                    "value": 14728.32
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 96
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 14728.32
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 285522
                },
                "vendoreCode": {
                    "id": "",
                    "value": "80201729"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Пена д/брит Gillette Sensitive д/чувс/кожи 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1254.48
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1254.48
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17392
                },
                "vendoreCode": {
                    "id": "",
                    "value": "75059537"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Пена д/брит Gillette Lemon Lime 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1254.48
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1254.48
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17394
                },
                "vendoreCode": {
                    "id": "",
                    "value": "13253565"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Гель п/бритья Gillette Series д/чувс/кожи 75мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2508.72
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2508.72
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17417
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81509846"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Гель д/брит Gillette Sensitive д/чувс/кожи 75мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1540.2
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1540.2
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17446
                },
                "vendoreCode": {
                    "id": "",
                    "value": "75059675"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станок д/брит Gillette однораз 3шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 80
                },
                "sumOrdered": {
                    "id": "",
                    "value": 4369.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 80
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 4369.6
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17476
                },
                "vendoreCode": {
                    "id": "",
                    "value": "13259371"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станок д/брит Gillette однораз 5шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 48
                },
                "sumOrdered": {
                    "id": "",
                    "value": 4071.36
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 48
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 4071.36
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17477
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81237866"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Mach3 2шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 50
                },
                "sumOrdered": {
                    "id": "",
                    "value": 15544.5
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 50
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 15544.5
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17481
                },
                "vendoreCode": {
                    "id": "",
                    "value": "GIN 530389           "
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Mach3 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5596.2
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5596.2
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17492
                },
                "vendoreCode": {
                    "id": "",
                    "value": "80227851"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станки д/брит Gillette BlueII Plus однораз 5шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3532.56
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3532.56
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17494
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станок д/брит Gillette BlueII Plus однораз 5шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 48
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5497.44
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 48
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5497.44
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17507
                },
                "vendoreCode": {
                    "id": "",
                    "value": "75015011"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Venus 4шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5038
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5038
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17523
                },
                "vendoreCode": {
                    "id": "",
                    "value": "80244134"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Станки д/брит Gillette BlueII однораз 5шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 48
                },
                "sumOrdered": {
                    "id": "",
                    "value": 4764.48
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 48
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 4764.48
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 17537
                },
                "vendoreCode": {
                    "id": "",
                    "value": "13277459"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кассеты Gillette Mach3 8шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 9948.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 9948.6
                },
                "segment": {
                    "id": "",
                    "value": "390 КОСМЕТИЧЕСКИЕ СРЕДСТВА "
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 134072
                },
                "vendoreCode": {
                    "id": "",
                    "value": "80227853"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел ср.п/ух.з/т"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010288"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098372"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Ariel Deluxe Color авт 450г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 22
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1806.64
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 22
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1806.64
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 12955
                },
                "vendoreCode": {
                    "id": "",
                    "value": "80248254"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Ariel Белая роза авт 3кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2969.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2969.4
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 12970
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81191737"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Ariel Горный родник автомат 3кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1484.7
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1484.7
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 12971
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81191725"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф Морозная свежесть руч 400г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 22
                },
                "sumOrdered": {
                    "id": "",
                    "value": 760.1
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 22
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 760.1
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 12977
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф Морозная свежесть руч 900г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 40
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3100.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 40
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3100.4
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 12979
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф 3в1 Свежий цвет авт 400г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 22
                },
                "sumOrdered": {
                    "id": "",
                    "value": 869.44
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 22
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 869.44
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 12984
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф Морозная свежесть авт 2кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 80
                },
                "sumOrdered": {
                    "id": "",
                    "value": 10185.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 80
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 10185.6
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13014
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф 3в1 Свежий цвет авт 2кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 80
                },
                "sumOrdered": {
                    "id": "",
                    "value": 10185.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 80
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 10185.6
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13015
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф 3в1 Свежесть долины роз авт 2кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 56
                },
                "sumOrdered": {
                    "id": "",
                    "value": 7129.92
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 56
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 7129.92
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13017
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Tide Color авт 4,5кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 4
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1992.2
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 4
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1992.2
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13039
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок Tide Альпийская свежесть руч стирка 400г"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 22
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1091.86
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 22
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1091.86
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13060
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Tide Color авт 3кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 18
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3459.78
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 18
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3459.78
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13062
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кондиционер Lenor Скандинавская весна 1л"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1510.8
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1510.8
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13095
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81515137"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кондиционер Lenor Альпийские луга 1л конц"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 60
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5717.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 60
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5717.4
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13113
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кондиционер Lenor Скандинавская весна конц 1л"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 60
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5717.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 60
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5717.4
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13114
                },
                "vendoreCode": {
                    "id": "",
                    "value": "5413149280724"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кондиционер Lenor д/чувст кожи дет 1л"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1815
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1815
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13116
                },
                "vendoreCode": {
                    "id": "",
                    "value": "5413149280786"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кондиционер Lenor Золотая орхидея 930мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 60
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5717.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 60
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5717.4
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 292587
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 524 352"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Tide Color Lenor Scent автомат 3кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 18
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3459.78
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 18
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3459.78
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 301308
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кондиционер Lenor Миндальное Масло д/чувст кожи 1л"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3630
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3630
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 301311
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Tide детский 4.5кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 8
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3984.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 8
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3984.4
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 301313
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Средство моющ д/пола/стен Mr.Proper Лимон 750мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 14
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1603.7
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 14
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1603.7
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 13296
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Средство д/посуды Fairy Сочный лимон 650мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 20
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2064.2
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 20
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2064.2
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 333689
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 563 002"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Средство д/посуды Fairy Сочный лимон 900мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1619.28
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1619.28
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 334147
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 563 003"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Средство д/посуды Fairy Сочный лимон 450мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 42
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2044.98
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 42
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2044.98
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 334153
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 563 006"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Средство д/посуды Fairy Чайное дерево и мята 450мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 42
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2044.98
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 42
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2044.98
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 334154
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 574 478"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Средство д/посуды Fairy Ромашка и витамин Е 450мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 42
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2044.98
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 42
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2044.98
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 334155
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 574 462"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Ariel Color style авт 3кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1484.7
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1484.7
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 85704
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Средство д/стир Миф 3в1 Морозная свежесть 1,56л"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2429.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2429.4
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 315431
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81572935"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Tide Для белого и цветного авт 3кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 18
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3459.78
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 18
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3459.78
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 333132
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81 586 128"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф 3в1 Свежесть мимозы авт 2кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 56
                },
                "sumOrdered": {
                    "id": "",
                    "value": 7129.92
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 56
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 7129.92
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 333136
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81586300"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф 3в1 Свежесть мимозы авт 4кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 8
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2699.36
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 8
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2699.36
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 333137
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81586301"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Трусики Pampers Pants Junior 12-18кг 15шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 8
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2810.48
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 8
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2810.48
                },
                "segment": {
                    "id": "",
                    "value": "290 ПРЕДМЕТЫ УХОДА ЗА ДЕТЬМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 279536
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Трусики Pampers Pants Extra Large от 16кг 14шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 4215.72
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 4215.72
                },
                "segment": {
                    "id": "",
                    "value": "290 ПРЕДМЕТЫ УХОДА ЗА ДЕТЬМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 387295
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81637797"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Миф 3в1 Свежесть долины роз авт 4кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 4
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1349.68
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 4
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1349.68
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 147597
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Подгузники Pampers Premium CareNewborn 2-5кг 22шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1610.16
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1610.16
                },
                "segment": {
                    "id": "",
                    "value": "290 ПРЕДМЕТЫ УХОДА ЗА ДЕТЬМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 305684
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81532764"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кондиционер Lenor Масло Ши 1785мл конц"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1548.18
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1548.18
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 377526
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Средство д/посуды Миф Алоэ вера 500мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 88
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2466.64
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 88
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2466.64
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 133980
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Средство д/посуды Миф АлоэВера+глицерин 1л"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 15
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1174.2
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 15
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1174.2
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 133981
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Подгузники Pampers Sleep&Play 5 11-18кг11шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 8
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1408.48
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 8
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1408.48
                },
                "segment": {
                    "id": "",
                    "value": "290 ПРЕДМЕТЫ УХОДА ЗА ДЕТЬМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 19838
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кондиционер Lenor Скандинавская весна 2л конц"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3096.36
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3096.36
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 89384
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кондиционер Lenor д/чувст кожи дет 2"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3096.36
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3096.36
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 89385
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Ariel 2в1 Color Ленор эффект 3кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1484.7
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1484.7
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 145106
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81191806"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Средство чист д/пола Mr.Proper Горный ручей 750мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 14
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1603.7
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 14
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1603.7
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 229294
                },
                "vendoreCode": {
                    "id": "",
                    "value": "50"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Средство д/посуды Миф Свежесть цитрусов 1л"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 30
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2348.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 30
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2348.4
                },
                "segment": {
                    "id": "",
                    "value": "327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 82964
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Tide 3в1 Lenor авт 3кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 18
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3459.78
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 18
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3459.78
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 153621
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Tide Альпийская свежесть авт 3кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 18
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3459.78
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 18
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3459.78
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 153623
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Ariel 2в1 Ленор эффект авт 3кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2969.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2969.4
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 153625
                },
                "vendoreCode": {
                    "id": "",
                    "value": "5413149601413"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир  Миф 3в1 Свежесть ландышей авт 2кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 8
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1358.08
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 8
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1358.08
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 153627
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Порошок стир Tide Color авт 1,5кг"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 500
                },
                "sumOrdered": {
                    "id": "",
                    "value": 62255
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 500
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 62255
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 174368
                },
                "vendoreCode": {
                    "id": "",
                    "value": "5413149343702"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Кондиционер Lenor Жемчужный пион 930мл конц"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 60
                },
                "sumOrdered": {
                    "id": "",
                    "value": 5717.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 60
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 5717.4
                },
                "segment": {
                    "id": "",
                    "value": "325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 326449
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81564927"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел Чистота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010290"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098369"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол Pantene Аква Лайт Питательный 250мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 861.42
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 861.42
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 174377
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81237760"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Naturella Classic Basic Normal 9шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 458.64
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 458.64
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 335779
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83 733 537"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Naturella Classic Basic Maxi 8шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 917.28
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 917.28
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 335781
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83 733 538"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Naturella Ultra Night Single 7шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1165.92
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1165.92
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 253321
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Discreet Deo Water Lily 100шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2100.9
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2100.9
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 125475
                },
                "vendoreCode": {
                    "id": "",
                    "value": "112"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Спрей д/вол Pantene Мгновенное увел густоты 150мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1258.26
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1258.26
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 274582
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Naturella Ultra Night Duo 14шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 180
                },
                "sumOrdered": {
                    "id": "",
                    "value": 16018.2
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 180
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 16018.2
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 237034
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол муж Head&Shoulders Компл уход 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1433.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1433.76
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 237355
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Naturella Ultra Maxi Duo 16шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 160
                },
                "sumOrdered": {
                    "id": "",
                    "value": 14238.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 160
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 14238.4
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 94495
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол Wella Восстановление и защита 500мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1318.32
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1318.32
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 176348
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81257102"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Бальзам д/вол Wella Volume Востанов и защита 500мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1318.32
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1318.32
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 176356
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81257119"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Naturella Camomile Normal 100шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2136.3
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2136.3
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 129842
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83713264"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол муж Head&Shoulders Old Spice 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1433.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1433.76
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 278646
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Always Fresh/Protect Normal 20шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 20
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1425.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 20
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1425.6
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 379244
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Naturella Ultra Normal Duo 20шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 180
                },
                "sumOrdered": {
                    "id": "",
                    "value": 16018.2
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 180
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 16018.2
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14123
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83717765"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Naturella Ultra Normal Single 10шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 72
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3497.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 72
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3497.76
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14124
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83719089"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Always Ultra Normal Plus Single 10шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 16
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1159.2
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 16
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1159.2
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14131
                },
                "vendoreCode": {
                    "id": "",
                    "value": "100"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Always Ultra Night Single 7шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 24
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1738.8
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 24
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1738.8
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14133
                },
                "vendoreCode": {
                    "id": "",
                    "value": "36535"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Always Ultra Super Plus Duo 16шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 16
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2245.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 16
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2245.76
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14136
                },
                "vendoreCode": {
                    "id": "",
                    "value": "4015400041801"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Always Ultra Night Duo 14шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 32
                },
                "sumOrdered": {
                    "id": "",
                    "value": 4491.52
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 32
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 4491.52
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14137
                },
                "vendoreCode": {
                    "id": "",
                    "value": "4015400032328"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Discreet Water Lily Multiform 20шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 54
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1935.36
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 54
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1935.36
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14158
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83728252"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Discreet WaterLily Multiform 60шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 8
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1044.48
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 8
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1044.48
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 14164
                },
                "vendoreCode": {
                    "id": "",
                    "value": "83733789"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Naturella Classic Maxi Single 8шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 18
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1058.04
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 18
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1058.04
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 301997
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки ежедн Naturella Camomile Plus Trio 58шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 10
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1057.6
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 10
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1057.6
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 302004
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол Head&Shoulders Густые и крепк 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 1433.76
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 1433.76
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 257157
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Прокладки Always Ultra Night Duo Deo 12шт"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 15
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2105.4
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 15
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2105.4
                },
                "segment": {
                    "id": "",
                    "value": "400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 285502
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол муж Head&Shoulders Освежающий 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 6
                },
                "sumOrdered": {
                    "id": "",
                    "value": 825.9
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 6
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 825.9
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 18817
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол Head&Shoulders 2в1 Основн уход 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 12
                },
                "sumOrdered": {
                    "id": "",
                    "value": 2867.52
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 12
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 2867.52
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 18819
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол Head&Shoulders 2в1 Основн уход 200мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 30
                },
                "sumOrdered": {
                    "id": "",
                    "value": 4129.5
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 30
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 4129.5
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 18823
                },
                "vendoreCode": {
                    "id": "",
                    "value": ""
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            },
            {
                "shop": {
                    "id": "",
                    "value": "Самбери 16 (ул.Шолом-Алейхема, 72, г. Биробиджан)"
                },
                "item": {
                    "id": "",
                    "value": "Шампунь д/вол Head&Shoulders Основной уход 400мл"
                },
                "quantityOrdered": {
                    "id": "",
                    "value": 18
                },
                "sumOrdered": {
                    "id": "",
                    "value": 3225.96
                },
                "quantityBrought": {
                    "id": "",
                    "value": 0
                },
                "sumBrought": {
                    "id": "",
                    "value": 0
                },
                "quantityUnderdelivery": {
                    "id": "",
                    "value": 18
                },
                "sumUnderdelivery": {
                    "id": "",
                    "value": 3225.96
                },
                "segment": {
                    "id": "",
                    "value": "395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ"
                },
                "category": {
                    "id": "",
                    "value": ""
                },
                "family": {
                    "id": "",
                    "value": ""
                },
                "itemCode": {
                    "id": "",
                    "value": 18840
                },
                "vendoreCode": {
                    "id": "",
                    "value": "81081581"
                },
                "manufacturer": {
                    "id": "",
                    "value": "Проктер Энд Гэмбел красота"
                },
                "orderNumber": {
                    "id": "",
                    "value": "AMB00010291"
                },
                "orderDate": {
                    "id": "",
                    "value": "29.12.2017"
                },
                "receiptDate": {
                    "id": "",
                    "value": "02.01.2018"
                },
                "documentDate": {
                    "id": "",
                    "value": "05.01.2018"
                },
                "numberTTN": {
                    "id": "",
                    "value": "khAPH098374"
                }
            }
        ]
    }
    '''


@router.get("/reports/actual_service_level/{supplier_id}")
async def api_undersupply_table(supplier_id, start: date, end: date):
    """
    Возвращает данные отчета "Текущий уровень сервиса поставщика"
    """
    content = json.loads(mock())
    return JSONResponse(status_code=200, content={'resultCode': content['error'],
                                                  'messages': content['messages'],
                                                  'data': content['data']})

    url = f'{LKP_1C_URL}undersupply/reports/actual_service_level/{supplier_id}/{start}/{end}/'
    return request_to_1c(url)

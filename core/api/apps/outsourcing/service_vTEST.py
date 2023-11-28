import json

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.exceptions import OutsourcingException
from core.api.apps.outsourcing.schemas.body import OutsourcingAddEmployeeBody, OutsourcingAddExcelEmployeeBody, \
    OutsourcingAddPretensionBody, OutsourcingApplicationAddRowBody, OutsourcingApplicationAddDayBody
from core.api.apps.outsourcing.service_v1 import AbstractOutsourcing


class OutsourcingServiceTEST(AbstractOutsourcing):

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception(f'при получении данных произошла ошибка')

        if not isinstance(content, dict) and content.status_code == 400:
            raise OutsourcingException(*json.loads(content.body).get('messages'))

        if content.get('error'):
            raise OutsourcingException(*content.get('messages'))

    async def get_applications(self, supplier_id=None, date_from=None, date_to=None, stores=None, type_work=None,
                               direction=None):
        if type_work:
            return [
                {
                    "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                    "direction": {"id": "0", "value": "Направление овощи"},
                    "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                    "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                    "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                    "outsourcingApplication": [
                        {
                            "date": "2023-07-13",
                            "timeStart": "09:00:00",
                            "timeEnd": "19:00:00",
                            "comment": "1 мужчина",
                            "countFact": 1,
                            "countPlan": 2,
                        },
                        {
                            "date": "2023-07-14",
                            "timeStart": "09:00:00",
                            "timeEnd": "19:00:00",
                            "comment": "1 мужчина",
                            "countFact": 1,
                            "countPlan": 2,
                        }
                    ]

                }]
        return [
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление овощи"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-13",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 02 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-15",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 03 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-16",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 04 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-18",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 05 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-15",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 06 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-19",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 07 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-17",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 07 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-17",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 07 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-17",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 07 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-17",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 07 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-17",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 07 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-17",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 07 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-17",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 07 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-17",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 07 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-17",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 07 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-17",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 07 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-17",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 07 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-17",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
            {
                "shop": {"id": "0", "value": "Самбери 07 (ул.Шкотова, 15А, г. Хабаровск)"},
                "direction": {"id": "0", "value": "Направление кондитерское"},
                "typeWork": {"id": "0", "value": "Выкладка товаров в торговых залах"},
                "guidStringTask": "erferf-erferferf-eeerferf-erreferf",
                "guidTask": "12ferf-e34erferf-56erferf-err84erf",
                "outsourcingApplication": [
                    {
                        "date": "2023-07-17",
                        "timeStart": "09:00:00",
                        "timeEnd": "19:00:00",
                        "comment": "1 мужчина",
                        "countFact": 0,
                        "countPlan": 2,
                    }
                ]

            },
        ]

    async def get_application_day_employees(self, supplier_id: str,
                                            date: str, store: str, type_work: str,
                                            direction: str, guid_task):
        return [{
            "employee": {"id": "454выvbzdbvамы5", "value": "Петров Иван Иванович"},
            "timeStart": '12:00:00',
            "timeEnd": "14:00:00"

        }]

    async def add_application_row(self, supplier_id, body: OutsourcingApplicationAddRowBody, user: User):
        return True

    async def add_application_day(self, supplier_id, body: OutsourcingApplicationAddDayBody, user: User):
        return True

    async def add_employee(self, supplier_id, body: OutsourcingAddEmployeeBody, user: User):

        return [{
            "employee": body.name,
            "employeeGuid": body.name,
            "city": body.city,
            "cityGuid": body.city,
            "date": '2023-01-01',
        }]

    async def get_employees(self, supplier_id=None, stores=None, employee_guid=None):
        if employee_guid:
            return [{
                "employee": 'Эксель 1 ',
                "employeeGuid": '4545аипавипл',
                "city": 'Хабаровск',
                "cityGuid": '458485',
                "date": '2023-01-01',
            }, {
                "employee": 'Эксель 2',
                "employeeGuid": '454выапыпимыамы5',
                "city": 'Хабаровск',
                "cityGuid": '458485',
                "date": '2023-01-01',
            }]

        return [{
            "employee": 'Иванов Иван Иванович',
            "employeeGuid": '4545',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Петров Иван Иванович',
            "employeeGuid": '454выvbzdbvамы5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ывzcvамв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454fывамв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ывfdhамв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ыjarвамв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ывjsrамв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ывsdefамв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ывertghамв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ывsthkамв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ывstkmамв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ыol;.вамв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ываaethмв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ывамiylв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ываyfilмв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ывrwyамв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ывeyaaамв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ываerhмв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454wryывамв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ыва;ui;мв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ывrhyareамв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ываjklмв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ываew3мв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ывry6oаew3мв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ываroeew3мв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ываyweuew3мв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иваjrн Иванович',
            "employeeGuid": '454ываhjedew3мв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ываeietiw3мв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        }, {
            "employee": 'Сидоров Иван Иванович',
            "employeeGuid": '454ываewet3мв5',
            "city": 'Хабаровск',
            "cityGuid": '458485',
            "date": '2023-01-01',
        },
        ]

    async def add_employee_excel(self, supplier_id, body: OutsourcingAddExcelEmployeeBody, user: User):
        return ['employeeGuid']

    async def delete_employee(self, supplier_id: str, employee_guid: str, user: User):
        return True

    async def add_pretension(self, supplier_id: str, body: OutsourcingAddPretensionBody, user: User):
        return 'pretensionGuid'

    async def get_pretensions(self, supplier_id: str, date_from=None, date_to=None, stores: str = None,
                              pretension_guid: str = None):
        if pretension_guid:
            return [
                {
                    "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                    "date": "2023-07-13",
                    "guid": "54654k54",
                    "name": "Претензия Обновленная",
                    "number": "0000005151",
                    "status": "Статус",
                    "responsible": "Иванов Иван",
                },

            ]
        return [
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "54654k54",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "sfs;po;iu",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "5465h454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "546545g4",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "5465f454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "546d5454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "5465s454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "5465a454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "54654]54",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "5465[454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "546p5454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "5465o454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "5465o4645654",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "546i5454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "54u65454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "54654u54",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "5465y454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "546t5454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "5rr465454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "54654ss54",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "5465j454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "546ws5454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "5465lh454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "5465fd454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "hkf",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "znh",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
            {
                "shop": {"id": "0", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
                "date": "2023-07-13",
                "guid": "5465tgtjr454",
                "name": "Претензия 1",
                "number": "0000005151",
                "status": "Статус",
                "responsible": "Иванов Иван",
            },
        ]

    async def get_pretension_info(self, pretension_id: str):
        return {
            "shop": {"id": "01", "value": "Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)"},
            "date": "2023-07-13",
            "guid": "546dfhn54k54",
            "name": "Претензия Новая",
            "number": "0000005151",
            "status": "Статус",
            "responsible": "Иванов Иван",
            'dateFrom': "2023-07-01",
            'dateTo': "2023-07-11",
            "comment": "test",
            "canEdit": True,
            "canSendToApprove": True,
            "employees": [
                {
                    "date": "2023-07-13",
                    "employee": {"id": "Иванов Иван", "value": "Иванов Иван"},
                    "direction": {"id": "Направление бакалея", "value": "Направление бакалея"},
                    "typeWork": {"id": "Выполнение отдельных кухонных работ",
                                 "value": "Выполнение отдельных кухонных работ"},
                    "countFact": 8,
                    "countPretension": 10
                },
                {
                    "date": "2023-07-13",
                    "employee": {"id": "Иванов Иван", "value": "Иванов Иван"},
                    "direction": {"id": "Направление бакалея", "value": "Направление бакалея"},
                    "typeWork": {"id": "Выполнение отдельных кухонных работ",
                                 "value": "Выполнение отдельных кухонных работ"},
                    "countFact": 8,
                    "countPretension": 11
                },
                {
                    "date": "2023-07-13",
                    "employee": {"id": "Иванов Иван", "value": "Иванов Иван"},
                    "direction": {"id": "Направление бакалея", "value": "Направление бакалея"},
                    "typeWork": {"id": "Выполнение отдельных кухонных работ",
                                 "value": "Выполнение отдельных кухонных работ"},
                    "countFact": 8,
                    "countPretension": 12
                },

            ]
        }

    async def get_employees_work_time(self, supplier_id: str, date_from=None, date_to=None, store: str = None,
                                      pretension_guid: str = None):
        return [
            {
                "date": "2023-07-13",
                "employee": {"id": "Иванов Иван", "value": "Иванов Иван"},
                "direction": {"id": "Направление бакалея", "value": "Направление бакалея"},
                "typeWork": {"id": "Выполнение отдельных кухонных работ",
                             "value": "Выполнение отдельных кухонных работ"},
                "countFact": 8,
            },
            {
                "date": "2023-07-13",
                "employee": {"id": "Иванов Иван", "value": "Иванов Иван"},
                "direction": {"id": "Направление бакалея", "value": "Направление бакалея"},
                "typeWork": {"id": "Выполнение отдельных кухонных работ",
                             "value": "Выполнение отдельных кухонных работ"},
                "countFact": 8,
            },
            {
                "date": "2023-07-13",
                "employee": {"id": "Иванов Иван", "value": "Иванов Иван"},
                "direction": {"id": "Направление бакалея", "value": "Направление бакалея"},
                "typeWork": {"id": "Выполнение отдельных кухонных работ",
                             "value": "Выполнение отдельных кухонных работ"},
                "countFact": 8,
            },
            {
                "date": "2023-07-13",
                "employee": {"id": "Иванов Иван", "value": "Иванов Иван"},
                "direction": {"id": "Направление бакалея", "value": "Направление бакалея"},
                "typeWork": {"id": "Выполнение отдельных кухонных работ",
                             "value": "Выполнение отдельных кухонных работ"},
                "countFact": 8,
            },
            {
                "date": "2023-07-13",
                "employee": {"id": "Иванов Иван", "value": "Иванов Иван"},
                "direction": {"id": "Направление бакалея", "value": "Направление бакалея"},
                "typeWork": {"id": "Выполнение отдельных кухонных работ",
                             "value": "Выполнение отдельных кухонных работ"},
                "countFact": 8,
            },
            {
                "date": "2023-07-13",
                "employee": {"id": "Иванов Иван", "value": "Иванов Иван"},
                "direction": {"id": "Направление бакалея", "value": "Направление бакалея"},
                "typeWork": {"id": "Выполнение отдельных кухонных работ",
                             "value": "Выполнение отдельных кухонных работ"},
                "countFact": 8,
            },
            {
                "date": "2023-07-13",
                "employee": {"id": "Иванов Иван", "value": "Иванов Иван"},
                "direction": {"id": "Направление бакалея", "value": "Направление бакалея"},
                "typeWork": {"id": "Выполнение отдельных кухонных работ",
                             "value": "Выполнение отдельных кухонных работ"},
                "countFact": 8,
            },
            {
                "date": "2023-07-13",
                "employee": {"id": "Иванов Иван", "value": "Иванов Иван"},
                "direction": {"id": "Направление бакалея", "value": "Направление бакалея"},
                "typeWork": {"id": "Выполнение отдельных кухонных работ",
                             "value": "Выполнение отдельных кухонных работ"},
                "countFact": 8,
            },
            {
                "date": "2023-07-13",
                "employee": {"id": "Иванов Иван", "value": "Иванов Иван"},
                "direction": {"id": "Направление бакалея", "value": "Направление бакалея"},
                "typeWork": {"id": "Выполнение отдельных кухонных работ",
                             "value": "Выполнение отдельных кухонных работ"},
                "countFact": 8,
            },
            {
                "date": "2023-07-13",
                "employee": {"id": "Иванов Иван", "value": "Иванов Иван"},
                "direction": {"id": "Направление бакалея", "value": "Направление бакалея"},
                "typeWork": {"id": "Выполнение отдельных кухонных работ",
                             "value": "Выполнение отдельных кухонных работ"},
                "countFact": 8,
            },
            {
                "date": "2023-07-13",
                "employee": {"id": "Иванов Иван", "value": "Иванов Иван"},
                "direction": {"id": "Направление бакалея", "value": "Направление бакалея"},
                "typeWork": {"id": "Выполнение отдельных кухонных работ",
                             "value": "Выполнение отдельных кухонных работ"},
                "countFact": 8,
            },
            {
                "date": "2023-07-13",
                "employee": {"id": "Иванов Иван", "value": "Иванов Иван"},
                "direction": {"id": "Направление бакалея", "value": "Направление бакалея"},
                "typeWork": {"id": "Выполнение отдельных кухонных работ",
                             "value": "Выполнение отдельных кухонных работ"},
                "countFact": 8,
            },
        ]

    async def get_pretension_attachments(self, application_id, file_id=None):
        if file_id:
            return [{"id": "1", "name": "новый файл", "date": "2023-07-01", "author": "автор"}]
        return [
            {"id": "2", "name": "файл", "date": "2023-06-01", "author": "автор"},
            {"id": "3", "name": "файл", "date": "2023-06-01", "author": "автор"},
            {"id": "4", "name": "файл", "date": "2023-06-01", "author": "автор"},
            {"id": "5", "name": "файл", "date": "2023-06-01", "author": "автор"},
            {"id": "6", "name": "файл", "date": "2023-06-01", "author": "автор"},
            {"id": "7", "name": "файл", "date": "2023-06-01", "author": "автор"},
            {"id": "8", "name": "файл", "date": "2023-06-01", "author": "автор"},
            {"id": "9", "name": "файл", "date": "2023-06-01", "author": "автор"},
            {"id": "10", "name": "файл", "date": "2023-06-01", "author": "автор"},
            {"id": "11", "name": "файл", "date": "2023-06-01", "author": "автор"},
            {"id": "12", "name": "файл", "date": "2023-06-01", "author": "автор"},
            {"id": "13", "name": "файл", "date": "2023-06-01", "author": "автор"},
            {"id": "14", "name": "файл", "date": "2023-06-01", "author": "автор"},
        ]

    async def post_pretension_attachment(self, application_id, body):
        return 'attachment_id'

    async def del_pretension_attachment(self, application_id, file_id, user: User):
        return True

    async def send_to_approve_pretension(self, pretension_id: str, user: User):
        print("1")

    async def get_outsourcing_statistic(self, supplier_id: str):
        return {'creating': 2, 'toBeAgreed': 1}

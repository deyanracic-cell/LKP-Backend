from core.api.apps.outsourcing.schemas.body import OutsourcingAddEmployeeBody, OutsourcingUnreliableEmployeeBody


def add_employee_to_unreliable_employee(data: OutsourcingAddEmployeeBody):
    return OutsourcingUnreliableEmployeeBody(
        firstname=data.firstname,
        surname=data.surname,
        patronymic=data.patronymic,
        birthdate=data.birthdate,
        passport_series=data.passport_series,
        passport_number=data.passport_number,
        address=data.address,
        file_data=data.file_data
    )
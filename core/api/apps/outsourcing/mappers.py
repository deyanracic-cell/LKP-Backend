from core.api.apps.outsourcing.schemas.body import OutsourcingAddEmployeeBody, OutsourcingUnreliableEmployeeBody


def add_employee_to_unreliable_employee(data: OutsourcingAddEmployeeBody):
    return OutsourcingUnreliableEmployeeBody(
        firstname=data.firstname,
        surname=data.surname,
        patronymic=data.patronymic,
        birthdate=data.birthdate,
        passportSeries=data.passport_series,
        passportNumber=data.passport_number,
        address=data.address,
        phone=data.phone,
        fileData=data.file_data
    )

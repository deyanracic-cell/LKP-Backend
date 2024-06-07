from core.api.apps.outsourcing.schemas.body import OutsourcingEmployee
from core.api.apps.outsourcing.schemas.data import OutsourcingUnreliableEmployee


def add_employee_to_unreliable_employee(employee: OutsourcingEmployee, email: str):
    return OutsourcingUnreliableEmployee(
        email=email,
        firstname=employee.firstname,
        surname=employee.surname,
        patronymic=employee.patronymic,
        birthdate=employee.birthdate,
        series=employee.passport_series,
        number=employee.passport_number,
        regAddress=employee.address,
        phone_number=employee.phone,
        fileData=employee.file_data
    )

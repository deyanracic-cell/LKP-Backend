from core.api.apps.outsourcing.schemas.body import OutsourcingEmployee
from core.api.apps.outsourcing.schemas.data import OutsourcingEmployeeExcelData, OutsourcingUnreliableEmployee


def add_employee_to_unreliable_employee(employee: OutsourcingEmployee, email: str):
    return OutsourcingUnreliableEmployee(
        inn=employee.inn,
        email=email,
        firstname=employee.firstname,
        surname=employee.surname,
        patronymic=employee.patronymic,
        birthdate=employee.birthdate,
        series=employee.passport_series,
        number=employee.passport_number,
        regAddress=employee.address,
        phone_number=employee.phone,
        fileData=employee.file_data,
        checkID=employee.check_id,
        old_surname=employee.old_surname,
        document_date=employee.passport_issue_date,
        guid_unreliable=employee.guid_unreliable,
    )


def upload_data_to_employee(employee: OutsourcingEmployeeExcelData, city_id: str):
    return OutsourcingEmployee(
        inn=employee.inn,
        name=f"{employee.surname} {employee.firstname} {employee.patronymic}",
        firstname=employee.firstname,
        surname=employee.surname,
        patronymic=employee.patronymic,
        birthdate=str(employee.birthdate),
        address=employee.address,
        passportSeries=employee.passport_series,
        passportNumber=employee.passport_number,
        phone=employee.phone,
        fileData=employee.file_data,
        checkID="",
        city=city_id,
        guidUnreliable="",
        oldSurname=employee.old_surname,
        passportIssueDate=str(employee.passport_issue_date),
    )

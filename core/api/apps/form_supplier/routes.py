from typing import Optional

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Body, Depends, Form, Path, Query, UploadFile

from core.api.apps.auth.models import User
from core.api.apps.form_supplier.containers import CacheContainer, FormSupplierContainer
from core.api.apps.form_supplier.exceptions import FormSupplierException, FormSupplierFileUploadException
from core.api.apps.form_supplier.models import FormSupplierStatuses
from core.api.apps.form_supplier.schemas.body import FormSupplierBody, FormSupplierEditRequest, FormSupplierFileAdd
from core.api.apps.form_supplier.schemas.data import TransportCity
from core.api.apps.form_supplier.schemas.responses import (
    CitiesSuccessResponseData,
    CommercialTermsRuleSuccessResponseData,
    ContactsSuccessResponseData,
    DiadocCounteragentsSuccessResponseData,
    FileListSuccessResponseData,
    FileUploadSuccessResponseData,
    FormatsSuccessResponseData,
    FormSupplierActiveSuccessResponseData,
    FormSupplierEditSuccessResponseData,
    FormSupplierSuccessResponseData,
    FreeDeliverySuccessResponseData,
    OrganizationTypesSuccessResponseData,
    ProvidersEDOSuccessResponseData,
    StandardFormContractSuccessResponseData,
    SupplierByNameSuccessResponseData,
    TaxSystemsSuccessResponseData,
    TempModesSuccessResponseData,
    TransportCitiesResponseData,
    ValueLabelSuccessResponseData,
)
from core.api.apps.form_supplier.service_v1 import FormSupplierService, RedisCacheService
from core.base.schemas.responses import ErrorResponseData, SuccessResponseData
from core.srv.dependencies import get_user

v1_0 = APIRouter()


@v1_0.get(
    "/supplier/info/{text}",
    responses={
        200: {"model": SupplierByNameSuccessResponseData, "description": "Success found user"},
        400: {"model": ErrorResponseData, "description": "Found user error"},
    },
)
@inject
async def api_get_supplier_info_by_name(
    text: str = Path(..., description="Текст названия"),
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает инфо компании по тексту
    """
    try:
        data = await service.get_data_by_name(text)
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return SupplierByNameSuccessResponseData(data=data)


@v1_0.get(
    "/organization_types",
    responses={
        200: {"model": OrganizationTypesSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_organization_types(
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает список типов организаций
    """
    try:
        data = await service.get_organization_types()
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return OrganizationTypesSuccessResponseData(data=data)


@v1_0.get(
    "/organization_status/trademark",
    responses={
        200: {"model": ValueLabelSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_organization_status_trademark(
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает список Статус в отношении категории или ТМ
    """
    try:
        data = await service.get_organization_status_trademark()
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return ValueLabelSuccessResponseData(data=data)


@v1_0.get(
    "/commercial_offer/types",
    responses={
        200: {"model": ValueLabelSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_commercial_offer_types(
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает список Вид коммерческого предложения * (Статус договора)
    """
    try:
        data = await service.get_commercial_offer_types()
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return ValueLabelSuccessResponseData(data=data)


@v1_0.get(
    "/method_sending",
    responses={
        200: {"model": ValueLabelSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_method_sending(
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает список Способ отправки грузов
    """
    try:
        data = await service.get_method_sending()
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return ValueLabelSuccessResponseData(data=data)


@v1_0.get(
    "/transfer_of_ownership",
    responses={
        200: {"model": ValueLabelSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_transfer_of_ownership(
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает список Переход права собственности
    """
    try:
        data = await service.get_transfer_of_ownership()
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return ValueLabelSuccessResponseData(data=data)


@v1_0.get(
    "/conditions_sending",
    responses={
        200: {"model": ValueLabelSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_conditions_sending(
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает список Условия отправки грузов
    """
    try:
        data = await service.get_conditions_sending()
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return ValueLabelSuccessResponseData(data=data)


@v1_0.get(
    "/free_delivery",
    responses={
        200: {"model": FreeDeliverySuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_free_delivery(
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает список Бесплатная доставка Поставщика до
    """
    try:
        data = await service.get_free_delivery()
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return FreeDeliverySuccessResponseData(data=data)


@v1_0.get(
    "/temp_modes",
    responses={
        200: {"model": TempModesSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_temp_modes(
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает список Рекомендуемый температурный режим для грузов
    """
    try:
        data = await service.get_temp_modes()
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return TempModesSuccessResponseData(data=data)


@v1_0.get(
    "/tax_systems",
    responses={
        200: {"model": TaxSystemsSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_tax_systems(
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает список Система налогообложения
    """
    try:
        data = await service.get_tax_systems()
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return TaxSystemsSuccessResponseData(data=data)


@v1_0.get(
    "/contacts",
    responses={
        200: {"model": ContactsSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_contacts(
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает список КОнтактов
    """
    try:
        data = await service.get_contacts()
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return ContactsSuccessResponseData(data=data)


@v1_0.get(
    "/cities",
    responses={
        200: {"model": CitiesSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_cities(service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service])):
    """
    Получает список Городов
    """
    try:
        data = await service.get_cities()
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return CitiesSuccessResponseData(data=data)


@v1_0.get(
    "/formats",
    responses={
        200: {"model": FormatsSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_formats(service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service])):
    """
    Получает список Форматов торговой сети
    """
    try:
        data = await service.get_formats()
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return FormatsSuccessResponseData(data=data)


@v1_0.get(
    "/commercial_terms_rule",
    responses={
        200: {"model": CommercialTermsRuleSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_commercial_terms_rule(
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает список правил Коммерческие условия
    """
    try:
        data = await service.get_commercial_terms_rule()
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return CommercialTermsRuleSuccessResponseData(data=data)


@v1_0.get(
    "/providers_edo",
    responses={
        200: {"model": ProvidersEDOSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_providers_edo(
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает список провайдеров ЭДО
    """
    try:
        data = await service.get_providers_edo()
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return ProvidersEDOSuccessResponseData(data=data)


@v1_0.get(
    "/diadoc_counteragents",
    responses={
        200: {"model": DiadocCounteragentsSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_diadoc_counteragents(
    query: str = Query(description="Запрос для поиска организации по наименованию ящика контрагента или ИНН"),
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает список провайдеров ЭДО
    """
    try:
        data = await service.diadoc_get_counteragents(query)
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return DiadocCounteragentsSuccessResponseData(data=data)


@v1_0.get(
    "/files",
    responses={
        200: {"model": FileListSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_files(service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service])):
    """
    Получает список файлов для прикрепления к анкете
    """
    try:
        data = await service.get_files()
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return FileListSuccessResponseData(data=data)


@v1_0.post(
    "/files",
    responses={
        200: {"model": FileUploadSuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def post_file(
    file: UploadFile,
    user: User = Depends(get_user),
    user_id: str = Form(..., alias="userId"),
    code_file: str = Form(..., alias="codeFile"),
    form_id: str = Form(..., alias="formId"),
    supplier_id: Optional[str] = Form(..., alias="supplierId"),
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Прикрепляет файл к заявке
    """
    try:
        data = await service.post_file(
            FormSupplierFileAdd(
                user_id=user.login, code_file=code_file, form_id=form_id, supplier_id=supplier_id, file=file
            )
        )
    except FormSupplierFileUploadException as e:
        return ErrorResponseData(messages=[e.detail])
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return FileUploadSuccessResponseData(data=data.model_dump())


@v1_0.delete(
    "/files/{form_id}/{id}",
    responses={
        200: {"model": SuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def delete_file(
    form_id: str = Path(..., description="Идентификатор анкеты"),
    id: str = Path(..., description="Идентификатор файла UploadFileFormSupplierHistory"),
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Удаляет файл
    """
    try:
        # TODO: проверять права на анкету
        await service.delete_file(form_id, id)
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return SuccessResponseData()


@v1_0.post(
    "/steps",
    responses={
        200: {"model": FormSupplierSuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
    },
)
@inject
async def save_form_steps_supplier(
    body: FormSupplierBody = Body(...),
    user: User = Depends(get_user),
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Сохранение регистрационной анкеты
    """
    try:
        data = await service.registration_partner_steps(user, body)
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return FormSupplierSuccessResponseData(data=data)


@v1_0.post(
    "/",
    responses={
        200: {"model": FormSupplierSuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
    },
)
@inject
async def save_form_supplier(
    body: FormSupplierBody = Body(...),
    user: User = Depends(get_user),
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Сохранение регистрационной анкеты и отправление на корпортал
    """

    data = await service.registration_partner_steps(user, body)

    try:
        await service.save_form_corportal(body)
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return FormSupplierSuccessResponseData(data=data)


@v1_0.post(
    "/edit",
    responses={
        200: {"model": FormSupplierEditSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_form_supplier_edit(
    body: FormSupplierEditRequest = Body(...),
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Поиск анкеты по ИНН и наименованию для предоставления доступа к редактированию
    """
    try:
        data = await service.find_form_for_edit(body.email, body.inn, body.name)
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return FormSupplierEditSuccessResponseData(data=data)


@v1_0.get(
    "/active/{user_login}",
    responses={
        200: {"model": FormSupplierActiveSuccessResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_active_form(
    user_login: str = Path(..., description="Пользователь"),
    # current_supplier: str = Path(..., description="Поставщик"),
    user: User = Depends(get_user),
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает активную анкету для редактирования
    """
    status_name = None
    try:
        user_login = user.login
        corportal_data = await service.check_status_form_corportal(user_login)
        form = await service.get_active_form(user_login, None)
        if form is not None:
            form = form.model_dump()
            try:
                status_name = FormSupplierStatuses(form["status"]).status_name
            except ValueError:
                pass
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return FormSupplierActiveSuccessResponseData(
        data={"formData": form, "corportalData": corportal_data, "status_name": status_name}
    )


@v1_0.get(
    "/standard_forms",
    responses={
        200: {"model": StandardFormContractSuccessResponseData, "description": "Success found user"},
        400: {"model": ErrorResponseData, "description": "Found user error"},
    },
)
@inject
async def api_get_standard_forms(
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает типовые формы договора
    """
    try:
        data = await service.get_standard_forms()
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return StandardFormContractSuccessResponseData(data=data)


@v1_0.get(
    "/transportcities",
    responses={
        200: {"model": TransportCitiesResponseData, "description": "Success found"},
        400: {"model": ErrorResponseData, "description": "Found error"},
    },
)
@inject
async def api_get_transportcities(
    redis: RedisCacheService = Depends(Provide[CacheContainer.service]),
    service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
):
    """
    Получает массив городов транспортной схемы
    """
    try:
        data = await redis.get_transport_cities()
        if not data:
            data = await service.get_transport_cities()
            await redis.set_transport_cities(data)
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    # Безопасная обработка данных
    if not data:
        data = []

    transport_cities = []
    for city in data:
        if isinstance(city, dict):
            transport_cities.append(TransportCity(**city))
        elif isinstance(city, str):
            # Если city - строка, создаем базовый объект TransportCity
            transport_cities.append(TransportCity(id=city, value=city, is_rc=False))
        else:
            # Пропускаем невалидные элементы
            continue

    return TransportCitiesResponseData(data=transport_cities)

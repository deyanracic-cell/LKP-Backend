from dependency_injector.wiring import inject, Provide
from fastapi import APIRouter, Depends, Path

from core.api.apps.form_supplier.containers import FormSupplierContainer
from core.api.apps.form_supplier.exceptions import FormSupplierException
from core.api.apps.form_supplier.schemas.responses import SupplierByNameSuccessResponseData
from core.api.apps.form_supplier.service_v1 import FormSupplierService
from core.base.schemas.responses import ErrorResponseData

v1_0 = APIRouter()


@v1_0.get("/supplier/info/{text}",
          responses={
              200: {"model": SupplierByNameSuccessResponseData, "description": "Success found user"},
              400: {"model": ErrorResponseData, "description": "Found user error"}
          })
@inject
async def api_get_supplier_info_by_name(text: str = Path(..., description="Текст названия"),
                                        service: FormSupplierService = Depends(
                                            Provide[FormSupplierContainer.form_supplier_service])):
    """
    Получает инфо компании по тексту
    """
    try:
        data = await service.get_data_by_name(text)
    except FormSupplierException as e:
        return ErrorResponseData(messages=e.args)

    return SupplierByNameSuccessResponseData(data=data)

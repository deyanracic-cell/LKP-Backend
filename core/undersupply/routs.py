from datetime import date
from fastapi import APIRouter
from core.srv.config import LKP_1C_URL
from core.srv.func.func import request_to_1c

router = APIRouter()


@router.get("/reports/actual_service_level/{supplier_id}")
async def api_undersupply_table(supplier_id, start: date, end: date):
    """
    Возвращает данные отчета "Текущий уровень сервиса поставщика"
    # """

    url = f'{LKP_1C_URL}undersupply/reports/actual_service_level/{supplier_id}/{start}/{end}/'
    return await request_to_1c(url)

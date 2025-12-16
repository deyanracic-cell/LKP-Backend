from fastapi import APIRouter

from core.api.apps.merchandising.routers.employee import v1_0 as employee_v_1_0
from core.api.apps.merchandising.routers.report import v1_0 as report_v_1_0
from core.api.apps.merchandising.routers.schedule import v1_0 as schedule_v_1_0

v1_0 = APIRouter()

v1_0.include_router(employee_v_1_0)
v1_0.include_router(schedule_v_1_0)
v1_0.include_router(report_v_1_0)

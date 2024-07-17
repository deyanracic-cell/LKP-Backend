from fastapi import APIRouter

from core.api.apps.outsourcing.routers.outsourcing import v1_0 as outsourcing_v_1_0
from core.api.apps.outsourcing.routers.employee import v1_0 as employee_v_1_0
from core.api.apps.outsourcing.routers.employee import v1_0_no_protection as employee_v_1_0_no_protection
from core.api.apps.outsourcing.routers.pretension import v1_0 as pretension_v_1_0
from core.api.apps.outsourcing.routers.report import v1_0 as report_v_1_0


v1_0 = APIRouter()
v1_0_no_protection = APIRouter()

v1_0.include_router(employee_v_1_0)
v1_0.include_router(outsourcing_v_1_0)
v1_0.include_router(pretension_v_1_0)
v1_0_no_protection.include_router(employee_v_1_0_no_protection)
v1_0.include_router(report_v_1_0)

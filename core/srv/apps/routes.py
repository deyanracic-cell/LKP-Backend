from fastapi import APIRouter, Depends
from core.admin.start import router as start_router
from core.auth import routers as auth_router
from core.banners.routers import router as banner_router
from core.comm.routers import router as comm_router
from core.promo.routers import router as promo_router
from core.srv.config import PREFIX_ADMIN
from core.srv.services.security.dependencies import verify_token_header
from core.undersupply.routs import router as undersupply_router
from core.scheduledelivery.routers import router as scheduledelivery_router
from core.user_managers.routes import router as user_router

from core.srv.apps.comm.routes import v1_0 as comm_v_1_0
from core.srv.apps.invoices.routes import v1_0 as invoices_v_1_0
from core.srv.apps.undersupply.routes import v1_0 as undersupply_v_1_0
from core.srv.apps.scheduledelivery.routes import v1_0 as scheduledelivery_v_1_0
from core.srv.apps.promo.routes import v1_0 as promo_v_1_0
from core.srv.apps.documents.routes import v1_0 as documents_v_1_0
from core.srv.apps.instructions.routes import v1_0 as instructions_v_1_0
from core.srv.apps.banners.routes import v1_0 as banners_v_1_0
from core.srv.apps.auth.routes import v1_0 as auth_v_1_0
from core.srv.apps.user_managers.routes import v1_0 as user_managers_v_1_0
from core.srv.config import API_VERSION
from core.documents.routers import router as document_router
from core.instructions.routers import router as instruction_router
router = APIRouter()

router.include_router(auth_v_1_0, prefix=f'{API_VERSION}/auth', tags=['auth'])
router.include_router(comm_v_1_0, prefix=f'{API_VERSION}/comm', tags=["comm"],
                      dependencies=[Depends(verify_token_header)])
router.include_router(undersupply_v_1_0, prefix=f'{API_VERSION}/undersupply', tags=["undersupply"],
                      dependencies=[Depends(verify_token_header)])
router.include_router(banners_v_1_0, prefix=f'{API_VERSION}/banners', tags=['banners'])
router.include_router(promo_v_1_0, prefix=f'{API_VERSION}/promo', tags=['promo'],
                      dependencies=[Depends(verify_token_header)])
router.include_router(scheduledelivery_v_1_0, prefix=f'{API_VERSION}/schedule_delivery', tags=["schedule_delivery"],
                      dependencies=[Depends(verify_token_header)])
router.include_router(user_managers_v_1_0, prefix=f'{API_VERSION}/user_handlers', tags=["user_handlers"],
                      dependencies=[Depends(verify_token_header)])
router.include_router(start_router, prefix=f'{PREFIX_ADMIN}')
router.include_router(invoices_v_1_0, prefix=f'{API_VERSION}/invoices', tags=['invoices'],
                      dependencies=[Depends(verify_token_header)])
router.include_router(documents_v_1_0, prefix=f'{API_VERSION}/documents', tags=['documents'])
router.include_router(instructions_v_1_0, prefix=f'{API_VERSION}/instructions', tags=['instructions'])

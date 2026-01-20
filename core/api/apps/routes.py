from fastapi import APIRouter, Depends, Security

from core.admin_panel.start import router as start_router
from core.api.apps.auth.routes import v1_0 as auth_v_1_0
from core.api.apps.banners.routes import v1_0 as banners_v_1_0
from core.api.apps.comm.routes import v1_0 as comm_v_1_0
from core.api.apps.documents.routes import v1_0 as documents_v_1_0
from core.api.apps.form_supplier.routes import v1_0 as form_supplier_v_1_0
from core.api.apps.instructions.routes import v1_0 as instructions_v_1_0
from core.api.apps.invoices.routes import v1_0 as invoices_v_1_0
from core.api.apps.merchandising.routers import v1_0 as merchandising_v_1_0
from core.api.apps.notifications.routes import v1_0 as notifications_v_1_0
from core.api.apps.outsourcing.routers import v1_0 as outsourcing_v_1_0
from core.api.apps.outsourcing.routers import v1_0_no_protection as outsourcing_v_1_0_no_protection
from core.api.apps.politics.routes import v1_0 as politics_v_1_0
from core.api.apps.price_change.routes import v1_0 as price_change_v_1_0
from core.api.apps.promo.routes import v1_0 as promo_v_1_0
from core.api.apps.registration.routes import v1_0 as registration_v_1_0
from core.api.apps.scheduledelivery.routes import v1_0 as scheduledelivery_v_1_0
from core.api.apps.tutorials.routes import v1_0 as tutorials_v_1_0
from core.api.apps.undersupply.routes import v1_0 as undersupply_v_1_0
from core.api.apps.user_managers.routes import v1_0 as user_managers_v_1_0
from core.api.apps.wares.routes import v1_0 as wares_v_1_0
from core.srv.config import API_VERSION, PREFIX_ADMIN
from core.srv.security.dependencies import RequestVerificationService
from core.srv.security.security import api_key_header

api_router = APIRouter()

# открытые endpoint'ы (не требующие авторизации)
public_router = APIRouter()

# защищенные endpoint'ы (требующие авторизацию пользователя)
auth_router = APIRouter(dependencies=[Security(api_key_header), Depends(RequestVerificationService.verify_token_auth)])

# защищенные endpoint'ы (требующие права на ресурсы)
protected_router = APIRouter(
    dependencies=[Security(api_key_header), Depends(RequestVerificationService.verify_token_header)]
)

public_router.include_router(auth_v_1_0, prefix=f"{API_VERSION}/auth", tags=["auth"])
public_router.include_router(registration_v_1_0, prefix=f"{API_VERSION}/registration", tags=["registration"])
public_router.include_router(banners_v_1_0, prefix=f"{API_VERSION}/banners", tags=["banners"])
public_router.include_router(start_router, prefix=f"{PREFIX_ADMIN}")
public_router.include_router(documents_v_1_0, prefix=f"{API_VERSION}/documents", tags=["documents"])
public_router.include_router(instructions_v_1_0, prefix=f"{API_VERSION}/instructions", tags=["instructions"])
public_router.include_router(politics_v_1_0, prefix=f"{API_VERSION}/politics", tags=["politics"])
public_router.include_router(outsourcing_v_1_0_no_protection, prefix=f"{API_VERSION}/outsourcing", tags=["outsourcing"])
public_router.include_router(tutorials_v_1_0, prefix=f"{API_VERSION}/tutorials", tags=["tutorials"])

protected_router.include_router(
    comm_v_1_0,
    prefix=f"{API_VERSION}/comm",
    tags=["comm"],
    dependencies=[Depends(RequestVerificationService.verify_token_header)],
)
protected_router.include_router(
    undersupply_v_1_0,
    prefix=f"{API_VERSION}/undersupply",
    tags=["undersupply"],
    dependencies=[Depends(RequestVerificationService.verify_token_header)],
)
protected_router.include_router(
    promo_v_1_0,
    prefix=f"{API_VERSION}/promo",
    tags=["promo"],
    dependencies=[Depends(RequestVerificationService.verify_token_header)],
)
protected_router.include_router(
    scheduledelivery_v_1_0,
    prefix=f"{API_VERSION}/schedule_delivery",
    tags=["schedule_delivery"],
    dependencies=[Depends(RequestVerificationService.verify_token_header)],
)
protected_router.include_router(
    user_managers_v_1_0,
    prefix=f"{API_VERSION}/user_handlers",
    tags=["user_handlers"],
    dependencies=[Depends(RequestVerificationService.verify_token_header)],
)
protected_router.include_router(
    invoices_v_1_0,
    prefix=f"{API_VERSION}/invoices",
    tags=["invoices"],
    dependencies=[Depends(RequestVerificationService.verify_token_header)],
)
protected_router.include_router(
    price_change_v_1_0,
    prefix=f"{API_VERSION}/price_change",
    tags=["price_change"],
    dependencies=[Depends(RequestVerificationService.verify_token_header)],
)
protected_router.include_router(
    wares_v_1_0,
    prefix=f"{API_VERSION}/wares",
    tags=["wares"],
    dependencies=[Depends(RequestVerificationService.verify_token_header)],
)
protected_router.include_router(
    outsourcing_v_1_0,
    prefix=f"{API_VERSION}/outsourcing",
    tags=["outsourcing"],
    dependencies=[Depends(RequestVerificationService.verify_token_header)],
)

protected_router.include_router(
    form_supplier_v_1_0,
    prefix=f"{API_VERSION}/form_supplier",
    tags=["form_supplier"],
    dependencies=[Depends(RequestVerificationService.verify_token_header)],
)

protected_router.include_router(
    merchandising_v_1_0,
    prefix=f"{API_VERSION}/merchandising",
    tags=["merchandising"],
    dependencies=[Depends(RequestVerificationService.verify_token_header)],
)

auth_router.include_router(notifications_v_1_0, prefix=f"{API_VERSION}/notifications", tags=["notifications"])


# подключение роутов к api роуту
api_router.include_router(public_router)
api_router.include_router(protected_router)
api_router.include_router(auth_router)

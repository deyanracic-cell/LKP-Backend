from fastapi import APIRouter

from core.admin_panel.banners import router as banner_router
from core.admin_panel.corportal_exchange import router as corportal_exchange_router
from core.admin_panel.customers import router as customers_router
from core.admin_panel.document_code_mappings import router as document_mappings_router
from core.admin_panel.documents import router as documents_router
from core.admin_panel.external_credentials import router as external_credentials_router
from core.admin_panel.instructions import router as instructions_router
from core.admin_panel.kafka_viewer import router as kafka_viewer_router
from core.admin_panel.legitimacy import router as legitimacy_router
from core.admin_panel.politics import router as politics_router
from core.admin_panel.registration import router as registration_router
from core.admin_panel.tutorial import router as tutorial_router
from core.admin_panel.upload_files import router as upload_files_routers
from core.admin_panel.user_permissions_report import router as user_permissions_report_router
from core.admin_panel.users_roles import router as users_roles_router
from core.srv.config import AUTHORIZED_ZONE, PREFIX_ADMIN

admin_panel_router = APIRouter(include_in_schema=False)

admin_panel_router.include_router(users_roles_router, prefix=f"{PREFIX_ADMIN}", tags=["admin/users", AUTHORIZED_ZONE])
admin_panel_router.include_router(
    customers_router, prefix=f"{PREFIX_ADMIN}/customers", tags=["admin/customers", AUTHORIZED_ZONE]
)
admin_panel_router.include_router(
    banner_router, prefix=f"{PREFIX_ADMIN}/banners", tags=["admin/banners", AUTHORIZED_ZONE]
)
admin_panel_router.include_router(
    legitimacy_router, prefix=f"{PREFIX_ADMIN}/legitimacy", tags=["admin/legitimacy", AUTHORIZED_ZONE]
)
admin_panel_router.include_router(
    politics_router, prefix=f"{PREFIX_ADMIN}/politics", tags=["admin/politics", AUTHORIZED_ZONE]
)
admin_panel_router.include_router(
    instructions_router, prefix=f"{PREFIX_ADMIN}/instructions", tags=["admin/instructions", AUTHORIZED_ZONE]
)
admin_panel_router.include_router(
    registration_router, prefix=f"{PREFIX_ADMIN}/registration", tags=["admin/registration", AUTHORIZED_ZONE]
)
admin_panel_router.include_router(
    documents_router, prefix=f"{PREFIX_ADMIN}/documents", tags=["admin/documents", AUTHORIZED_ZONE]
)
admin_panel_router.include_router(
    document_mappings_router,
    prefix=f"{PREFIX_ADMIN}/document-mappings",
    tags=["admin/document-mappings", AUTHORIZED_ZONE],
)
admin_panel_router.include_router(
    upload_files_routers, prefix=f"{PREFIX_ADMIN}/upload_files", tags=["admin/upload_files", AUTHORIZED_ZONE]
)
admin_panel_router.include_router(
    user_permissions_report_router, prefix=f"{PREFIX_ADMIN}", tags=["admin/permissions_report", AUTHORIZED_ZONE]
)
admin_panel_router.include_router(
    tutorial_router, prefix=f"{PREFIX_ADMIN}/tutorials", tags=["admin/tutorials", AUTHORIZED_ZONE]
)
admin_panel_router.include_router(kafka_viewer_router, prefix=f"{PREFIX_ADMIN}", tags=["admin/kafka", AUTHORIZED_ZONE])
admin_panel_router.include_router(
    corportal_exchange_router, prefix=f"{PREFIX_ADMIN}", tags=["admin/corportal", AUTHORIZED_ZONE]
)
admin_panel_router.include_router(
    external_credentials_router, prefix=f"{PREFIX_ADMIN}", tags=["admin/external_credentials", AUTHORIZED_ZONE]
)

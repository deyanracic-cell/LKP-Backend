from dependency_injector import containers, providers

from core.api.apps.form_supplier.service_v1 import FormSupplierService, RedisCacheService
from core.srv.config import REDIS_TIMEOUT
from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.documents.containers import DocumentsContainer
from core.srv.services.external_services_container import ExternalServicesContainer
from core.srv.services.radis.containers import RedisCache, RedisCacheCoreContainer
from core.srv.services.validators.containers import ValidatorsContainer


class FormSupplierContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения FormSupplier"""

    wiring_config = containers.WiringConfiguration(
        modules=[
            ".routes",
            "core.api.apps.auth.routes",
            # "core.srv.login_redirect",
            # "core.srv.func.func",
        ]
    )

    _core = providers.Container(ServiceCoreContainer, app_name=providers.Object("Security"))

    # Контейнер внешних сервисов с протоколами
    _external_services = providers.Container(ExternalServicesContainer)
    # Новая функциональность - контейнер документов
    _documents_container = providers.Container(DocumentsContainer)

    _validation_container = providers.Container(ValidatorsContainer)

    form_supplier_service = providers.Factory(
        FormSupplierService,
        client1c_service=_external_services.client1c_service,
        corportal_service=_external_services.corportal_service,
        dadata_service=_external_services.dadata_service,
        diadoc_service=_external_services.diadoc_service,
        idoc_service=_external_services.idoc_service,
        documents_container=_documents_container,
        validation_service=_validation_container,
    )


class CacheContainer(containers.DeclarativeContainer):
    """Контейнер для работы с кешем"""

    wiring_config = containers.WiringConfiguration(
        modules=[".routes", "core.api.apps.auth.routes", "core.api.apps.form_supplier.routes"]
    )

    _cache = providers.Container(RedisCacheCoreContainer)

    service = providers.Factory(
        RedisCacheService,
        cache=providers.Singleton(RedisCache, redis=_cache.client),
        expires_in=REDIS_TIMEOUT * 5,
    )

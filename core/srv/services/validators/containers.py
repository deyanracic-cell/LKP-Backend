"""
Dependency injection контейнеров для сервисов документов
"""

from dependency_injector import containers, providers

from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.validators.form_supplier_validators import FormSupplierValidation


class ValidatorsContainer(containers.DeclarativeContainer):
    """Контейнер для сервисов документов"""

    _core = providers.Container(ServiceCoreContainer, app_name=providers.Object("Validators"))

    validators_code_mapping_service = providers.Factory(
        FormSupplierValidation,
    )

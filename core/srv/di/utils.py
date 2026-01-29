from typing import Dict

from dependency_injector import containers

from core.api.apps.auth.containers import AuthContainer
from core.api.apps.banners.containers import BannersContainer, ReportContainer
from core.api.apps.comm.containers import CommContainer
from core.api.apps.documents.containers import DocumentsContainer
from core.api.apps.form_supplier.containers import CacheContainer, FormSupplierContainer
from core.api.apps.instructions.containers import InstructionsContainer
from core.api.apps.invoices.containers import InvoiceContainer
from core.api.apps.merchandising.containers import MerchandisingContainer
from core.api.apps.notifications.containers import NotificationsContainer
from core.api.apps.outsourcing.containers import OutsourcingContainer
from core.api.apps.politics.containers import PoliticsContainer
from core.api.apps.price_change.containers import PriceChangeContainer
from core.api.apps.promo.containers import PromoContainer
from core.api.apps.registration.containers import RegistrationContainer
from core.api.apps.scheduledelivery.containers import ScheduleDeliveryContainer
from core.api.apps.tutorials.containers import TutorialsContainer
from core.api.apps.undersupply.containers import UndersupplyContainer
from core.api.apps.user_managers.containers import UserManagersContainer
from core.api.apps.wares.containers import WaresContainer
from core.srv.services.excel.containers import ExcelAppContainer
from core.srv.services.external_services_container import ExternalServicesContainer
from core.srv.services.security.containers import SecurityAppContainer
from core.srv.services.tasks.containers import UploadUserTo1CTasksContainer
from core.srv.services.undersupply.services.transfer.containers import OrderHistoryTransferAppContainer
from core.srv.services.users.containers import UsersAppContainer


class DIUtils:

    @classmethod
    def initialize_containers(cls) -> Dict:
        """
        Инициализация всех контейнеров DI

        Если не создать контейнеры, то не произойдет auto wiring
        """
        containers_dict = dict(
            presentation=cls.initialize_presentation_containers(),
            services=cls.initialize_service_containers(),
            integration=cls.initialize_integration_containers(),
        )

        if "services" in containers_dict and "external_services" in containers_dict["services"]:
            containers_dict["services"]["external_services"].wire()

        return containers_dict

    @classmethod
    def initialize_presentation_containers(cls) -> Dict:
        """
        Инициализация контейнеров слоя представления
        """
        return dict(
            api=cls.initialize_presentation_api_containers(),
        )

    @classmethod
    def initialize_presentation_api_containers(cls) -> Dict[str, containers.DeclarativeContainer]:
        """
        Инициализация контейнеров API слоя представления
        """
        return dict(
            user_managers=UserManagersContainer(),
            comm=CommContainer(),
            documents=DocumentsContainer(),
            instructions=InstructionsContainer(),
            politics=PoliticsContainer(),
            banners=BannersContainer(),
            tutorials=TutorialsContainer(),
            invoice=InvoiceContainer(),
            undersupply=UndersupplyContainer(),
            schedule_delivery=ScheduleDeliveryContainer(),
            promo=PromoContainer(),
            price_change=PriceChangeContainer(),
            form_supplier=FormSupplierContainer(),
            outsourcing=OutsourcingContainer(),
            wares=WaresContainer(),
            notifications=NotificationsContainer(),
            banners_report=ReportContainer(),
            merchandising=MerchandisingContainer(),
        )

    @classmethod
    def initialize_service_containers(cls) -> Dict[str, containers.DeclarativeContainer]:
        """
        Инициализация контейнеров сервисного слоя
        """
        return dict(
            security=SecurityAppContainer(),
            users=UsersAppContainer(),
            auth=AuthContainer(),
            registration=RegistrationContainer(),
            excel_app=ExcelAppContainer(),
            external_services=ExternalServicesContainer(),
        )

    @classmethod
    def initialize_integration_containers(cls) -> Dict[str, containers.DeclarativeContainer]:
        """
        Инициализация контейнеров интеграции
        """
        return dict(
            upload_user_to_1c_tasks=UploadUserTo1CTasksContainer(),
            upload_order_history=OrderHistoryTransferAppContainer(),
            cache_container=CacheContainer(),
        )

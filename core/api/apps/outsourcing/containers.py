from dependency_injector import containers, providers

from core.api.apps.comm.containers import CommContainer
from core.api.apps.outsourcing.service_vTEST import OutsourcingServiceTEST
from core.api.apps.outsourcing.services.v1.employee import OutsourcingEmployeeServiceImpl
from core.api.apps.outsourcing.services.v1.outsourcing import OutsourcingServiceImpl
from core.api.apps.outsourcing.services.v1.pretension import OutsourcingPretensionServiceImpl
from core.api.apps.outsourcing.services.v1.reports.plan_fact_divergence import PlanFactDivergenceReportServiceImpl
from core.api.apps.outsourcing.services.v1.reports.quality_of_work import QualityOfWorkReportServiceImpl
from core.api.apps.outsourcing.services.v1.reports.sheet_completed import SheetCompletedReportServiceImpl
from core.api.apps.outsourcing.services.v1.unreliable import OutsourcingUnreliableServiceImpl
from core.srv.config import LKP_1C_URL, LKP_AUTHORIZATION, UNRELIABLE_AUTHORIZATION, UNRELIABLE_URL
from core.srv.func.http_client import AsyncBaseApi
from core.srv.messages_log import MessagesLog
from core.srv.services.client1c_outsourcing_service import Client1cOutsourcingService
from core.srv.services.client_1c.containers import Client1cContainer
from core.srv.services.client_1c.services.client_1c import Client1cService
from core.srv.services.excel.containers import ExcelAppContainer


class OutsourcingContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Outsourcing"""

    wiring_config = containers.WiringConfiguration(packages=[".routers"])

    # HTTP-клиент для unreliable сервиса
    _unreliable_http_client = providers.Factory(AsyncBaseApi)

    # Logger instance provider
    _unreliable_logger = providers.Factory(MessagesLog)

    _client_unreliable = providers.Singleton(
        Client1cService,
        authorization=UNRELIABLE_AUTHORIZATION,
        api_client=_unreliable_http_client,
        logger_instance=_unreliable_logger,
        base_url=UNRELIABLE_URL,
    )

    unreliable_service = providers.Singleton(OutsourcingUnreliableServiceImpl, _client_unreliable=_client_unreliable)

    # HTTP-клиент для outsourcing сервиса
    _outsourcing_http_client = providers.Factory(AsyncBaseApi)
    _outsourcing_logger = providers.Factory(MessagesLog)

    # Специализированный клиент для outsourcing эндпоинтов
    outsourcing_client = providers.Singleton(
        Client1cOutsourcingService,
        authorization=f"Basic {LKP_AUTHORIZATION}",
        api_client=_outsourcing_http_client,
        logger_instance=_outsourcing_logger,
        base_url=LKP_1C_URL,
    )

    employee_service = providers.Singleton(
        OutsourcingEmployeeServiceImpl,
        _client1C=Client1cContainer.service,
        _unreliable_service=unreliable_service,
        _client_excel=ExcelAppContainer.service,
        _comm_service=CommContainer.comm_service,
        _cities=None,
    )

    outsourcing_service = providers.Singleton(
        OutsourcingServiceImpl,
        _client1C=Client1cContainer.service,
        _client1C_outsourcing=outsourcing_client,
        _employee_service=employee_service,
    )

    pretension_service = providers.Singleton(
        OutsourcingPretensionServiceImpl,
        _client1C=Client1cContainer.service,
    )

    outsourcing_service_test = providers.Singleton(
        OutsourcingServiceTEST,
        _client1C=Client1cContainer.service,
        _client_excel=ExcelAppContainer.service,
        _comm_service=CommContainer.comm_service,
        _cities=None,
    )

    sheet_completed_report = providers.Singleton(
        SheetCompletedReportServiceImpl,
        _client1C=Client1cContainer.service,
    )

    plan_fact_divergence_report = providers.Singleton(
        PlanFactDivergenceReportServiceImpl,
        _client1C=Client1cContainer.service,
    )

    quality_of_work_report = providers.Singleton(
        QualityOfWorkReportServiceImpl,
        _client1C=Client1cContainer.service,
    )

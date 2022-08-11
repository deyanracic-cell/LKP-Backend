from dependency_injector import containers, providers

from core.srv.db.repositories.tasks import TasksMongoRepository
from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.tasks.services import TasksService


class TasksContainer(containers.DeclarativeContainer):
    """Контейнер приложения Задачи"""

    wiring_config = containers.WiringConfiguration(modules=(
        "core.api.apps.auth.routes"
    ))

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("Tasks")
    )

    service = providers.Factory(
        TasksService,
        app_logger=_core.app_logger,
        _tasks_repository=providers.Factory(TasksMongoRepository)
    )

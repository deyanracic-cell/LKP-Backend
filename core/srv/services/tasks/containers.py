from typing import Optional

from dependency_injector import containers, providers

from core.srv.db.repositories.tasks import TasksMongoRepository
from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.tasks.services import TasksService
from odmantic import Model, EmbeddedModel


class AbstractTask(Model):
    name: str
    priority: int


class DataTest(EmbeddedModel):
    test1: Optional[str]
    test2: Optional[bool]


class Task(Model, AbstractTask):
    data: Optional[DataTest]

class TasksContainer(containers.DeclarativeContainer):
    """Контейнер приложения Задачи"""

    wiring_config = containers.WiringConfiguration(modules=(
        "core.api.apps.auth.routes",
    ))

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("Tasks")
    )

    service = providers.Factory(
        TasksService,
        app_logger=_core.app_logger,
        _tasks_repository=providers.Factory(TasksMongoRepository, _model=Task)
    )

from dependency_injector import containers, providers

from core.srv.db.repositories.tasks import TasksMongoRepository
from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.tasks.models import UploadUserTo1CTask, UpdateAccessGroupIn1CTask
from core.srv.services.tasks.services import TasksService


class UploadUserTo1CTasksContainer(containers.DeclarativeContainer):
    """Контейнер приложения Задачи"""

    wiring_config = containers.WiringConfiguration(modules=(
        "core.api.apps.auth.routes",
        "core.api.apps.user_managers.user_managers",
    ))

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("Tasks")
    )

    _tasks_repository = providers.Factory(
        TasksMongoRepository,
        _model=UploadUserTo1CTask
    )

    service = providers.Factory(
        TasksService,
        app_logger=_core.app_logger,
        _name='upload_user_to_1c',
        _tasks_repository=_tasks_repository
    )


class UpdateUserIn1CTasksContainer(containers.DeclarativeContainer):
    """Контейнер приложения Задачи"""

    wiring_config = containers.WiringConfiguration(modules=(
        "core.api.apps.user_managers.user_managers",
    ))

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("Tasks")
    )

    _tasks_repository = providers.Factory(
        TasksMongoRepository,
        _model=UploadUserTo1CTask
    )

    service = providers.Factory(
        TasksService,
        app_logger=_core.app_logger,
        _name='update_user_in_1c',
        _tasks_repository=_tasks_repository
    )


class UpdateAccessGroupsIn1CTasksContainer(containers.DeclarativeContainer):
    """Контейнер приложения Задачи"""

    wiring_config = containers.WiringConfiguration(modules=(
        "core.api.apps.user_managers.user_managers",
    ))

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("Tasks")
    )

    _tasks_repository = providers.Factory(
        TasksMongoRepository,
        _model=UpdateAccessGroupIn1CTask
    )

    service = providers.Factory(
        TasksService,
        app_logger=_core.app_logger,
        _name='update_access_groups_in_1c',
        _tasks_repository=_tasks_repository
    )

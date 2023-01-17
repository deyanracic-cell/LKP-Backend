from typing import Dict

from dependency_injector import containers

from core.srv.services.security.containers import SecurityAppContainer
from core.srv.services.tasks.containers import UploadUserTo1CTasksContainer
from core.srv.services.users.containers import UsersAppContainer


class DIUtils:

    @classmethod
    def initialize_containers(cls) -> Dict:
        """
        Инициализация всех контейнеров DI

        Если не создать контейнеры, то не произойдет auto wiring
        """
        return dict(
            presentation=cls.initialize_presentation_containers(),
            services=cls.initialize_service_containers(),
            integration = cls.initialize_integration_containers()
        )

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

        )

    @classmethod
    def initialize_service_containers(cls) -> Dict[str, containers.DeclarativeContainer]:
        """
        Инициализация контейнеров сервисного слоя
        """
        return dict(
            security=SecurityAppContainer(),
            users=UsersAppContainer(),
            upload_user_to_1c_tasks=UploadUserTo1CTasksContainer(),
        )

    @classmethod
    def initialize_integration_containers(cls) -> Dict[str, containers.DeclarativeContainer]:
        """
        Инициализация контейнеров интеграции
        """
        return dict(

        )

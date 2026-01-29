"""Тесты для user_services_managers.py (UserServiceManager).

Запуск:
    python -m pytest core/api/apps/user_managers/tests/test_user_services_managers.py -v

Запуск с покрытием:
    python -m pytest core/api/apps/user_managers/tests/test_user_services_managers.py --cov=core\
     --cov-report=html --cov-report=term --cov-config=.coveragerc -v
"""

from unittest.mock import AsyncMock, patch

import pytest
from odmantic import ObjectId

from core.api.apps.auth.models import Role, Service, User
from core.api.apps.user_managers.user_services_managers import UserServiceManager, UserServiceRoleDBManger


class TestUserServiceManager:
    """Тесты для UserServiceManager

    Запуск:
    pytest core/api/apps/user_managers/tests/test_user_services_managers.py::TestUserServiceManager -v
    """

    @pytest.fixture
    def mock_user(self):
        """Фикстура с мок пользователем"""
        return User(
            login="test@test.com",
            email="test@test.com",
            services=["service1", "service2"],
            roles=[],
        )

    @pytest.fixture
    def mock_services(self):
        """Фикстура с мок сервисами"""
        role1_id = ObjectId()
        role2_id = ObjectId()
        service1 = Service(name="service1", roles=[role1_id])
        service2 = Service(name="service2", roles=[role2_id])
        service3 = Service(name="service3", roles=[role1_id, role2_id])
        return [service1, service2, service3]

    @pytest.mark.asyncio
    async def test_join_new_and_old_services(self, mock_user):
        """Тест объединения новых и старых сервисов"""
        new_services = ["service2", "service3", "service4"]
        manager = UserServiceManager(new_services=new_services, user=mock_user)

        await manager._join_new_and_old_services()

        # Проверяем что service2 остался (был в обоих списках)
        assert "service2" in manager.user.services
        # Проверяем что service3 и service4 добавлены
        assert "service3" in manager.user.services
        assert "service4" in manager.user.services
        # service1 должен отсутствовать т.к. его нет в новых
        assert "service1" not in manager.user.services

    @pytest.mark.asyncio
    async def test_save_new_services(self, mock_user, mock_services):
        """Тест сохранения новых сервисов"""
        new_services = ["service3", "service_new"]
        manager = UserServiceManager(new_services=new_services, user=mock_user)

        with patch("core.api.apps.user_managers.user_services_managers.engine") as mock_engine:
            # service3 существует, service_new нет
            async def mock_find_one(model, condition):
                if model == Service:
                    if "service3" in str(condition):
                        return mock_services[2]
                return None

            mock_engine.find_one = AsyncMock(side_effect=mock_find_one)
            mock_engine.save_all = AsyncMock()

            await manager._save_new_services()

            # Проверяем что save_all вызван для нового сервиса
            mock_engine.save_all.assert_called_once()
            saved_services = mock_engine.save_all.call_args[0][0]
            assert len(saved_services) == 1
            assert saved_services[0].name == "service_new"

    @pytest.mark.asyncio
    async def test_set_roles_by_services(self, mock_user, mock_services):
        """Тест установки ролей по сервисам"""
        mock_user.services = ["service1", "service3"]
        manager = UserServiceManager(new_services=[], user=mock_user)

        with patch("core.api.apps.user_managers.user_services_managers.engine") as mock_engine:

            async def mock_find_one(model, condition):
                if model == Service:
                    for service in mock_services:
                        if service.name in str(condition):
                            return service
                elif model == Role:
                    # Возвращаем роль без excluded
                    return None
                return None

            mock_engine.find_one = AsyncMock(side_effect=mock_find_one)

            await manager._set_roles_by_services()

            # Проверяем что роли добавлены (service1 + service3)
            assert len(manager.user.roles) >= 2

    @pytest.mark.asyncio
    async def test_get_excluded_roles(self, mock_user):
        """Тест получения исключенных ролей"""
        excluded_role_id = ObjectId()
        normal_role_id = ObjectId()
        mock_user.roles = [excluded_role_id, normal_role_id]

        manager = UserServiceManager(new_services=[], user=mock_user)

        excluded_role = Role(id=excluded_role_id, name="excluded_role", access=[], disabled=False, excluded=True)
        normal_role = Role(id=normal_role_id, name="normal_role", access=[], disabled=False, excluded=False)

        with patch("core.api.apps.user_managers.user_services_managers.engine") as mock_engine:

            async def mock_find_one(model, condition):
                if model == Role:
                    # ODMantic передает QueryExpression, проверяем через str
                    condition_str = str(condition)
                    if str(excluded_role_id) in condition_str:
                        return excluded_role
                    elif str(normal_role_id) in condition_str:
                        return normal_role
                return None

            mock_engine.find_one = AsyncMock(side_effect=mock_find_one)

            result = await manager._get_excluded_roles()

            assert len(result) == 1
            assert excluded_role_id in result
            assert normal_role_id not in result

    @pytest.mark.asyncio
    async def test_get_started_with_services(self, mock_user, mock_services):
        """Тест полного цикла обработки сервисов"""
        new_services = ["service3"]
        manager = UserServiceManager(new_services=new_services, user=mock_user)

        with patch("core.api.apps.user_managers.user_services_managers.engine") as mock_engine:

            async def mock_find_one(model, condition):
                if model == Service:
                    for service in mock_services:
                        if service.name in str(condition):
                            return service
                elif model == Role:
                    return None
                return None

            mock_engine.find_one = AsyncMock(side_effect=mock_find_one)
            mock_engine.save_all = AsyncMock()

            await manager.get_started_with_services()

            # Проверяем что сервисы объединены
            assert "service3" in manager.user.services
            # Проверяем что роли установлены
            assert len(manager.user.roles) >= 1


class TestUserServiceRoleDBManger:
    """Тесты для UserServiceRoleDBManger

    Запуск:
    pytest core/api/apps/user_managers/tests/test_user_services_managers.py::TestUserServiceRoleDBManger -v
    """

    @pytest.fixture
    def mock_service(self):
        """Фикстура с мок сервисом"""
        role_id = ObjectId()
        return Service(name="test_service", roles=[role_id])

    @pytest.fixture
    def mock_users(self):
        """Фикстура с мок пользователями"""
        user1 = User(
            login="user1@test.com",
            email="user1@test.com",
            services=["test_service", "other_service"],
            roles=[],
        )
        user2 = User(
            login="user2@test.com",
            email="user2@test.com",
            services=["test_service"],
            roles=[],
        )
        return [user1, user2]

    @pytest.mark.asyncio
    async def test_delete_services_of_user(self, mock_service):
        """Тест удаления сервиса у пользователей"""
        new_roles = [ObjectId()]
        manager = UserServiceRoleDBManger(service=mock_service, new_roles=new_roles)

        with patch("core.api.apps.user_managers.user_services_managers.engine") as mock_engine:
            mock_collection = AsyncMock()
            mock_collection.update_many = AsyncMock()
            mock_engine.get_collection = lambda x: mock_collection  # Обычная функция, не AsyncMock

            await manager.delete_services_of_user()

            # Проверяем что update_many был вызван
            mock_collection.update_many.assert_called_once()
            call_args = mock_collection.update_many.call_args
            # Проверяем фильтр
            assert "services" in call_args[0][0]
            assert mock_service.name in call_args[0][0]["services"]["$in"]

    @pytest.mark.asyncio
    async def test_change_user_roles_by_service_v1(self, mock_service, mock_users):
        """Тест обновления ролей пользователей (версия 1)"""
        new_roles = [ObjectId(), ObjectId()]
        manager = UserServiceRoleDBManger(service=mock_service, new_roles=new_roles)

        other_service = Service(name="other_service", roles=[ObjectId()])

        with patch("core.api.apps.user_managers.user_services_managers.engine") as mock_engine:
            mock_engine.find = AsyncMock(return_value=mock_users)

            async def mock_find_one(model, condition):
                if model == Service and "other_service" in str(condition):
                    return other_service
                return None

            mock_engine.find_one = AsyncMock(side_effect=mock_find_one)

            mock_collection = AsyncMock()
            mock_collection.update_one = AsyncMock()
            mock_engine.get_collection = lambda x: mock_collection  # Обычная функция

            await manager.change_user_roles_by_service_v1()

            # Проверяем что update_one вызван для каждого пользователя
            assert mock_collection.update_one.call_count == 2

    @pytest.mark.asyncio
    async def test_change_user_roles_by_service_v3(self, mock_service):
        """Тест быстрого обновления ролей (версия 3)"""
        new_roles = [ObjectId()]
        manager = UserServiceRoleDBManger(service=mock_service, new_roles=new_roles)

        with patch("core.api.apps.user_managers.user_services_managers.engine") as mock_engine:
            mock_collection = AsyncMock()
            mock_collection.update_many = AsyncMock()
            mock_engine.get_collection = lambda x: mock_collection  # Обычная функция

            await manager.change_user_roles_by_service_v3()

            # Проверяем что update_many был вызван
            mock_collection.update_many.assert_called_once()
            call_args = mock_collection.update_many.call_args
            # Проверяем что устанавливаются новые роли
            assert call_args[0][1]["$set"]["roles"] == new_roles

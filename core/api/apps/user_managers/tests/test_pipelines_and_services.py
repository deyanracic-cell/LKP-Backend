"""Тесты для pipelines.py и дополнительные тесты user_services_managers.py.

Запуск:
    python -m pytest core/api/apps/user_managers/tests/test_pipelines_and_services.py -v

Запуск с покрытием:
    python -m pytest core/api/apps/user_managers/tests/test_pipelines_and_services.py --cov=core\
     --cov-report=html --cov-report=term --cov-config=.coveragerc -v
"""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from odmantic import ObjectId

from core.api.apps.auth.models import Service, User
from core.api.apps.user_managers.pipelines import get_user_roles_pipeline
from core.api.apps.user_managers.user_services_managers import UserServiceRoleDBManger


class TestGetUserRolesPipeline:
    """Тесты для функции get_user_roles_pipeline

    Запуск:
    pytest core/api/apps/user_managers/tests/test_pipelines_and_services.py::TestGetUserRolesPipeline -v
    """

    def test_get_user_roles_pipeline_structure(self):
        """Тест корректной структуры pipeline"""
        service_name = "test_service"
        pipeline = get_user_roles_pipeline(service_name)

        assert isinstance(pipeline, list)
        assert len(pipeline) > 0

        assert "$match" in pipeline[0]
        assert pipeline[0]["$match"]["services"]["$in"] == [service_name]

        assert "$unwind" in pipeline[1]
        assert pipeline[1]["$unwind"]["path"] == "$services"

        assert "$lookup" in pipeline[2]
        assert pipeline[2]["$lookup"]["from"] == "service"
        assert pipeline[2]["$lookup"]["localField"] == "services"

    def test_get_user_roles_pipeline_with_different_services(self):
        """Тест pipeline с разными именами сервисов"""
        service_names = ["service1", "another_service", "test_123"]

        for service_name in service_names:
            pipeline = get_user_roles_pipeline(service_name)
            assert pipeline[0]["$match"]["services"]["$in"] == [service_name]

    def test_get_user_roles_pipeline_stages_order(self):
        """Тест корректного порядка стадий pipeline"""
        pipeline = get_user_roles_pipeline("test")

        expected_stages = ["$match", "$unwind", "$lookup", "$addFields", "$group", "$unset"]

        for i, expected_stage in enumerate(expected_stages):
            assert expected_stage in pipeline[i], f"Стадия {i} должна быть {expected_stage}"

    def test_get_user_roles_pipeline_group_stage_fields(self):
        """Тест что group стадия сохраняет все необходимые поля пользователя"""
        pipeline = get_user_roles_pipeline("test")

        group_stage = next((stage for stage in pipeline if "$group" in stage), None)
        assert group_stage is not None

        required_fields = ["UUID", "email", "name", "phone", "roles", "suppliers", "services"]

        for field in required_fields:
            assert field in group_stage["$group"], f"Поле {field} должно быть в стадии $group"


class TestChangeUserRolesByServiceV2:
    """Тесты для метода change_user_roles_by_service_v2

    Запуск:
    pytest core/api/apps/user_managers/tests/test_pipelines_and_services.py::TestChangeUserRolesByServiceV2 -v
    """

    @pytest.fixture
    def mock_service(self):
        """Фикстура с мок сервисом"""
        role_id1 = ObjectId()
        role_id2 = ObjectId()
        return Service(name="test_service", roles=[role_id1, role_id2])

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
    async def test_change_user_roles_by_service_v2_success(self, mock_service):
        """Тест успешного обновления ролей через pipeline (v2)"""
        new_roles = [ObjectId(), ObjectId()]
        manager = UserServiceRoleDBManger(service=mock_service, new_roles=new_roles)

        mock_docs = [
            {
                "_id": "user1@test.com",
                "name": "User 1",
                "email": "user1@test.com",
                "roles": new_roles,
                "services": ["test_service", "other_service"],
            },
            {
                "_id": "user2@test.com",
                "name": "User 2",
                "email": "user2@test.com",
                "roles": new_roles,
                "services": ["test_service"],
            },
        ]

        with patch("core.api.apps.user_managers.user_services_managers.engine") as mock_engine:
            mock_collection = MagicMock()
            mock_aggregate = MagicMock()
            mock_aggregate.to_list = AsyncMock(return_value=mock_docs)
            mock_collection.aggregate = MagicMock(return_value=mock_aggregate)
            mock_engine.get_collection = MagicMock(return_value=mock_collection)

            mock_engine.save_all = AsyncMock()

            with patch("core.api.apps.auth.models.User.parse_doc") as mock_parse_doc:
                mock_parse_doc.side_effect = lambda doc: User(
                    login=doc["_id"],
                    email=doc["email"],
                    name=doc["name"],
                    roles=doc["roles"],
                    services=doc["services"],
                )

                await manager.change_user_roles_by_service_v2()

                mock_collection.aggregate.assert_called_once()
                call_args = mock_collection.aggregate.call_args[0][0]
                assert isinstance(call_args, list)
                assert "$match" in call_args[0]

                mock_engine.save_all.assert_called_once()
                saved_users = mock_engine.save_all.call_args[0][0]
                assert len(saved_users) == 2

    @pytest.mark.asyncio
    async def test_change_user_roles_by_service_v2_no_users(self, mock_service):
        """Тест метода v2 когда пользователи не найдены"""
        new_roles = [ObjectId()]
        manager = UserServiceRoleDBManger(service=mock_service, new_roles=new_roles)

        with patch("core.api.apps.user_managers.user_services_managers.engine") as mock_engine:
            mock_collection = MagicMock()
            mock_aggregate = MagicMock()
            mock_aggregate.to_list = AsyncMock(return_value=[])
            mock_collection.aggregate = MagicMock(return_value=mock_aggregate)
            mock_engine.get_collection = MagicMock(return_value=mock_collection)
            mock_engine.save_all = AsyncMock()

            await manager.change_user_roles_by_service_v2()

            mock_engine.save_all.assert_called_once()
            saved_users = mock_engine.save_all.call_args[0][0]
            assert len(saved_users) == 0

    @pytest.mark.asyncio
    async def test_change_user_roles_by_service_v2_uses_pipeline(self, mock_service):
        """Тест что метод v2 использует get_user_roles_pipeline"""
        new_roles = [ObjectId()]
        manager = UserServiceRoleDBManger(service=mock_service, new_roles=new_roles)

        with patch("core.api.apps.user_managers.user_services_managers.engine") as mock_engine:
            mock_collection = MagicMock()
            mock_aggregate = MagicMock()
            mock_aggregate.to_list = AsyncMock(return_value=[])
            mock_collection.aggregate = MagicMock(return_value=mock_aggregate)
            mock_engine.get_collection = MagicMock(return_value=mock_collection)
            mock_engine.save_all = AsyncMock()

            await manager.change_user_roles_by_service_v2()

            mock_collection.aggregate.assert_called_once()

            pipeline_arg = mock_collection.aggregate.call_args[0][0]

            assert isinstance(pipeline_arg, list)
            assert len(pipeline_arg) > 0
            assert "$match" in pipeline_arg[0]
            assert pipeline_arg[0]["$match"]["services"]["$in"] == [mock_service.name]


class TestUserServiceManagerProperties:
    """Тесты для свойств UserServiceManager

    Запуск:
    pytest core/api/apps/user_managers/tests/test_pipelines_and_services.py::TestUserServiceManagerProperties -v
    """

    def test_new_services_property_getter(self):
        """Тест геттера свойства new_services"""
        from core.api.apps.user_managers.user_services_managers import UserServiceManager

        user = User(login="test@test.com", email="test@test.com")
        services = ["service1", "service2"]
        manager = UserServiceManager(new_services=services, user=user)

        assert manager.new_services == services
        assert len(manager.new_services) == 2

    def test_new_services_property_setter(self):
        """Тест сеттера свойства new_services"""
        from core.api.apps.user_managers.user_services_managers import UserServiceManager

        user = User(login="test@test.com", email="test@test.com")
        manager = UserServiceManager(new_services=[], user=user)

        new_services = ["service3", "service4"]
        manager.new_services = new_services

        assert manager.new_services == new_services
        assert "service3" in manager.new_services

    def test_user_property_getter(self):
        """Тест геттера свойства user"""
        from core.api.apps.user_managers.user_services_managers import UserServiceManager

        user = User(login="test@test.com", email="test@test.com")
        manager = UserServiceManager(new_services=[], user=user)

        assert manager.user == user
        assert manager.user.login == "test@test.com"

    def test_user_property_setter(self):
        """Тест сеттера свойства user"""
        from core.api.apps.user_managers.user_services_managers import UserServiceManager

        user1 = User(login="user1@test.com", email="user1@test.com")
        manager = UserServiceManager(new_services=[], user=user1)

        user2 = User(login="user2@test.com", email="user2@test.com")
        manager.user = user2

        assert manager.user == user2
        assert manager.user.login == "user2@test.com"

    def test_exclude_services_generator(self):
        """Тест метода _exclude_services_gen"""
        from core.api.apps.user_managers.user_services_managers import UserServiceManager

        user = User(login="test@test.com", email="test@test.com", services=["service1", "service2", "service3"])
        new_services = ["service2", "service4"]
        manager = UserServiceManager(new_services=new_services, user=user)

        excluded = list(manager._exclude_services_gen())

        assert len(excluded) == 1
        assert "service2" in excluded
        assert "service1" not in excluded
        assert "service3" not in excluded

"""Тесты редактирования сервисов пользователя в админ-панели"""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from core.api.apps.auth.models import User


@pytest.mark.asyncio
async def test_services_with_selected():
    """Проверка формирования списка сервисов с отметками выбранных"""
    from core.admin_panel.users_roles import services_with_selected

    # Создаём моки с явными атрибутами
    mock_svc1 = MagicMock()
    mock_svc1.name = "service1"
    mock_svc1.title = "Service 1"

    mock_svc2 = MagicMock()
    mock_svc2.name = "service2"
    mock_svc2.title = "Service 2"

    mock_svc3 = MagicMock()
    mock_svc3.name = "service3"
    mock_svc3.title = "Service 3"

    mock_services = [mock_svc1, mock_svc2, mock_svc3]

    with patch("core.admin_panel.users_roles.engine") as mock_engine:
        mock_engine.find = AsyncMock(return_value=mock_services)

        # Тест с выбранными сервисами
        selected = ["service1", "service3"]
        result = await services_with_selected(selected)

        assert len(result) == 3
        assert result[0]["name"] == "service1"
        assert result[0]["selected"] is True
        assert result[1]["name"] == "service2"
        assert result[1]["selected"] is False
        assert result[2]["name"] == "service3"
        assert result[2]["selected"] is True


@pytest.mark.asyncio
async def test_user_get_loads_services():
    """Проверка загрузки сервисов при GET /admin/users/{login}"""
    from fastapi import Request

    mock_request = MagicMock(spec=Request)
    login = "testuser"

    mock_user = MagicMock(login="testuser", name="Test User", services=["service1", "service2"], roles=[], customers=[])

    mock_user_service = AsyncMock()
    mock_user_service.get_user_by_id = AsyncMock(return_value=mock_user)

    with (
        patch("core.admin_panel.users_roles.roles_with_selected") as mock_roles,
        patch("core.admin_panel.users_roles.services_with_selected") as mock_services,
        patch("core.admin_panel.users_roles.get_item_user") as mock_get_user,
        patch("core.admin_panel.users_roles.engine") as mock_engine,
        patch("core.admin_panel.users_roles.templates") as mock_templates,
    ):

        mock_roles.return_value = []
        mock_services.return_value = [
            {"name": "service1", "title": "Service 1", "selected": True},
            {"name": "service2", "title": "Service 2", "selected": True},
        ]
        mock_get_user.return_value = mock_user
        mock_engine.find = AsyncMock(return_value=[])

        # Вызываем функцию напрямую без DI
        from core.admin_panel import users_roles

        original_func = users_roles.user_get.__wrapped__
        await original_func(mock_request, login, mock_user_service)

        # Проверяем, что services_with_selected был вызван
        mock_services.assert_called_once_with(["service1", "service2"])

        # Проверяем, что в контекст шаблона переданы сервисы
        call_args = mock_templates.TemplateResponse.call_args
        context = call_args[0][1]
        assert "services" in context
        assert len(context["services"]) == 2


@pytest.mark.asyncio
async def test_user_post_saves_services():
    """Проверка сохранения сервисов при POST /admin/users/{login}"""
    from fastapi import Request

    from core.admin_panel.users_roles import user_post
    from core.api.apps.auth.models import Service

    mock_request = MagicMock(spec=Request)
    mock_form = MagicMock()

    def get_form_value(key):
        return {
            "name": "Test User",
            "email": "test@example.com",
            "phone": None,
            "UUID": "",
            "not_use_phone": None,
            "main_user": None,
            "password": None,
        }.get(key)

    def get_form_list(key):
        return {"services[]": ["service1", "service3"]}.get(key, [])

    mock_form.get = MagicMock(side_effect=get_form_value)
    mock_form.getlist = MagicMock(side_effect=get_form_list)

    mock_request.form = AsyncMock(return_value=mock_form)

    mock_user = MagicMock(spec=User)
    mock_user.login = "testuser"
    mock_user.email = None

    # Создаём моки сервисов с явными атрибутами и ролями
    role1 = MagicMock()
    role1.id = "role1_id"

    role2 = MagicMock()
    role2.id = "role2_id"

    mock_service1 = MagicMock()
    mock_service1.name = "service1"
    mock_service1.roles = [role1.id]

    mock_service3 = MagicMock()
    mock_service3.name = "service3"
    mock_service3.roles = [role2.id, role1.id]

    async def find_one_side_effect(model, condition):
        """Обработка поиска сервисов по имени"""
        if model != Service:
            return None

        # Извлекаем имя сервиса из условия ODMantic
        service_name = None
        # pylint: disable=protected-access
        if hasattr(condition, "_rhs"):
            service_name = condition._rhs
        elif hasattr(condition, "right"):
            service_name = condition.right
        else:
            cond_str = str(condition)
            if "service1" in cond_str:
                service_name = "service1"
            elif "service3" in cond_str:
                service_name = "service3"

        if service_name == "service1":
            return mock_service1
        elif service_name == "service3":
            return mock_service3
        return None

    # Мокируем tasks service
    mock_tasks_service = MagicMock()
    mock_tasks_service.add = AsyncMock()

    with (
        patch("core.admin_panel.users_roles.get_user_from_login") as mock_get,
        patch("core.admin_panel.users_roles.engine") as mock_engine,
        patch("core.admin_panel.users_roles.validate_email") as mock_validate,
        patch("core.admin_panel.users_roles.UpdateUserIn1CTasksContainer") as mock_container,
    ):

        mock_get.return_value = mock_user
        mock_engine.find_one = AsyncMock(side_effect=find_one_side_effect)
        mock_engine.save = AsyncMock()
        mock_validate.return_value = True
        mock_container.return_value.service.return_value = mock_tasks_service

        result = await user_post(mock_request, "testuser")

        # Проверяем, что сервисы установлены в объект user
        assert mock_user.services == [
            "service1",
            "service3",
        ], f"Expected ['service1', 'service3'], got {mock_user.services}"

        # Проверяем, что роли установлены из сервисов
        assert set(mock_user.roles) == {role1.id, role2.id}, f"Expected roles from services, got {mock_user.roles}"

        # Проверяем, что engine.save был вызван (изменения записаны в БД)
        mock_engine.save.assert_called_once_with(mock_user)

        # Проверяем, что создана задача отправки в 1С
        mock_tasks_service.add.assert_called_once()

        # Проверяем, что вернулся редирект
        assert result.status_code == 303
        assert "/admin/users" in result.headers.get("location", "")

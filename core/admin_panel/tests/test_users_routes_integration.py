"""Интеграционные тесты для проверки routing endpoint удаления пользователей"""

import pytest
from fastapi import FastAPI

from core.admin_panel.users_roles import router


@pytest.fixture
def app():
    """Фикстура для создания тестового FastAPI приложения"""
    app = FastAPI()
    app.include_router(router, prefix="/admin")
    return app


class TestUserDeleteLocalRouting:
    """Интеграционные тесты routing для локального удаления пользователя"""

    def test_routes_registered_correctly(self, app):
        """Проверка, что оба route зарегистрированы в приложении"""
        routes = {route.path for route in app.routes}

        assert (
            "/admin/user-delete-local/{elm_id}" in routes
        ), "Route /admin/user-delete-local/{elm_id} не зарегистрирован!"
        assert "/admin/user-delete/{elm_id}" in routes, "Route /admin/user-delete/{elm_id} не зарегистрирован!"

    def test_route_methods(self, app):
        """Проверка, что routes используют правильные HTTP методы"""
        routes_map = {route.path: route.methods for route in app.routes}

        # Оба endpoint должны использовать GET метод
        assert "GET" in routes_map.get(
            "/admin/user-delete-local/{elm_id}", set()
        ), "Route /admin/user-delete-local/{elm_id} должен использовать GET метод!"
        assert "GET" in routes_map.get(
            "/admin/user-delete/{elm_id}", set()
        ), "Route /admin/user-delete/{elm_id} должен использовать GET метод!"

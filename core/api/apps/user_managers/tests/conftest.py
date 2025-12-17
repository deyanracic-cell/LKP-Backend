"""Фикстуры для тестов user_managers"""

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from core.app import app as fastapi_app
from core.srv.security.dependencies import RequestVerificationService
from core.srv.security.security import api_key_header


@pytest.fixture(scope="session")
def app() -> FastAPI:
    """Возвращает экземпляр FastAPI приложения"""
    return fastapi_app


@pytest.fixture
async def async_client(app: FastAPI) -> AsyncClient:
    """Возвращает асинхронный HTTP клиент с обходом авторизации"""

    # Мокируем проверку авторизации для тестов
    async def mock_api_key():
        return "test-api-key"

    async def mock_verify_token_header(request):
        # Ничего не делаем, просто пропускаем проверку
        pass

    app.dependency_overrides[api_key_header] = mock_api_key
    app.dependency_overrides[RequestVerificationService.verify_token_header] = mock_verify_token_header

    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client

    # Очищаем переопределения после тестов
    app.dependency_overrides.clear()

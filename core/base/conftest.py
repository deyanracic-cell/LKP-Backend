"""
Базовые фикстуры для тестов
"""

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from core.app import app as fastapi_app


@pytest.fixture(scope="session")
def app() -> FastAPI:
    """
    Возвращает экземпляр FastAPI приложения
    """
    return fastapi_app


@pytest.fixture
async def async_client(app: FastAPI) -> AsyncClient:
    """
    Возвращает асинхронный HTTP клиент
    """
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.fixture
async def user_token() -> str:
    """
    Возвращает тестовый токен пользователя
    """
    return "test-token-123"

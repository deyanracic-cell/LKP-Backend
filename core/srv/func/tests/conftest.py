"""
Конфигурация pytest для тестов функциональных модулей
"""

from unittest.mock import MagicMock

import httpx
import pytest
from fastapi import FastAPI


@pytest.fixture
def app() -> FastAPI:
    """Mock FastAPI app for BaseTestCase"""
    return MagicMock(spec=FastAPI)


@pytest.fixture
async def async_client() -> httpx.AsyncClient:
    """Mock AsyncClient for BaseTestCase"""
    return MagicMock(spec=httpx.AsyncClient)


@pytest.fixture
def user_token() -> str:
    """Mock user token for AuthorizedTestCase"""
    return "mock_jwt_token_12345"

from unittest.mock import MagicMock

import httpx
import pytest
from fastapi import FastAPI


@pytest.fixture
def app() -> FastAPI:
    """Мок FastAPI приложения для BaseTestCase"""
    return MagicMock(spec=FastAPI)


@pytest.fixture
async def async_client() -> httpx.AsyncClient:
    """Мок AsyncClient для BaseTestCase"""
    return MagicMock(spec=httpx.AsyncClient)


@pytest.fixture
def user_token() -> str:
    """Мок токена пользователя для AuthorizedTestCase"""
    return "mock_jwt_token_12345"

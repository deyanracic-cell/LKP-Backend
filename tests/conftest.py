import dataclasses
import datetime
from typing import Dict, Literal, Optional
from unittest.mock import Mock

import httpx
import pytest
from fastapi import FastAPI

try:
    import pytest_asyncio
except ImportError:
    pytest_asyncio = None

from core.api.apps.auth.models import User
from core.srv.db.mongodb import engine
from core.srv.services.security.containers import SecurityAppContainer
from core.srv.services.security.schemas.token import SecurityTokenData
from core.srv.services.security.services.user_security import UserSecurityService

pytestmark = pytest.mark.asyncio

AuthHeader = Dict[Literal["Authorization"], str]


@dataclasses.dataclass(frozen=True, slots=True)
class BaseData:
    url: str
    login: str


@dataclasses.dataclass(slots=True)
class EnvData:
    base: BaseData
    security: Optional[SecurityTokenData]


@pytest.fixture(scope="session")
def env_data() -> EnvData:
    base = BaseData(url="http://localhost:8080/api/v1.0/", login="bogomiev")
    security = None
    return EnvData(base=base, security=security)


@pytest.fixture(scope="session")
def user_security_service() -> UserSecurityService:
    return SecurityAppContainer.user_security_service()


@pytest.fixture(scope="session")
def client_headers() -> dict:
    return {
        "Content-Type": "application/json",
    }


# Фикстуры для BaseTestCase
@pytest.fixture
def app() -> FastAPI:
    """Mock FastAPI app for BaseTestCase"""
    return Mock(spec=FastAPI)


@pytest.fixture
async def async_client() -> httpx.AsyncClient:
    """Mock AsyncClient for BaseTestCase"""
    return Mock(spec=httpx.AsyncClient)


@pytest.fixture
def user_token() -> str:
    """Mock user token for AuthorizedTestCase"""
    return "mock_jwt_token_12345"


@pytest_asyncio.fixture(scope="session")
def anonymous_client(
    env_data: EnvData,
    client_headers: dict,
) -> httpx.AsyncClient:
    return httpx.AsyncClient(base_url=env_data.base.url, headers=client_headers)


@pytest_asyncio.fixture(scope="session")
async def auth_header(
    env_data: EnvData,
    user_security_service: UserSecurityService,
) -> AuthHeader:
    if env_data.security is None or datetime.datetime.now() < datetime.datetime.fromtimestamp(
        env_data.security.expires_in
    ):
        # todo
        user = await engine.find_one(User, User.login == env_data.base.login)
        assert user is not None
        token_data = user_security_service.create_token_data_by_user(user=user)
        env_data.security = token_data

    return {"Authorization": f"JWT {env_data.security.access_token}"}


@pytest_asyncio.fixture()
async def client(
    env_data: EnvData,
    client_headers: dict,
    auth_header: AuthHeader,
) -> httpx.AsyncClient:
    headers = {
        **client_headers,
        **auth_header,
    }
    return httpx.AsyncClient(base_url=env_data.base.url, headers=headers)

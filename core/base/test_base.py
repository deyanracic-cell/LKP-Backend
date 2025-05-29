"""
Базовые классы для тестов
"""

import pytest
from fastapi import FastAPI
from httpx import AsyncClient


class BaseTestCase:
    """
    Базовый класс для тестов

    Запуск тестов этого класса:
    python -m pytest core --cov=core --cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @pytest.fixture(autouse=True)
    async def setup(self, app: FastAPI, async_client: AsyncClient):
        """
        Настройка тестового окружения
        """
        self.app = app
        self.client = async_client


class AuthorizedTestCase(BaseTestCase):
    """
    Базовый класс для тестов с авторизацией

    Запуск тестов этого класса:
    python -m pytest core --cov=core --cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @pytest.fixture(autouse=True)
    async def setup_auth(self, user_token: str):
        """
        Настройка авторизации для тестов
        """
        self.headers = {"Authorization": f"Bearer {user_token}"}

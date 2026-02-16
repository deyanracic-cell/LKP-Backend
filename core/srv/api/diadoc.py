import requests
from odmantic import query

from core.base.models import ExternalCredentials
from core.srv.config import DIADOC_CLIENT_ID, DIADOC_LOGIN, DIADOC_MY_BOX_ID, DIADOC_PASSWORD
from core.srv.db.mongodb import engine


class DiadocException(Exception):
    """Базовое исключение diadoc."""


class Diadoc:
    def __init__(self):
        self.token = None
        self.base_url = "https://diadoc-api.kontur.ru"
        self.my_box_id = None
        self.client_id = None
        self.login = None
        self.password = None
        self._credentials_loaded = False

    async def _load_credentials(self):
        """Загрузка credentials из БД (последняя запись) или fallback на settings."""
        if self._credentials_loaded:
            return

        creds = await engine.find_one(ExternalCredentials, sort=query.desc(ExternalCredentials.updated_at))
        if creds and creds.diadoc_client_id and creds.diadoc_login and creds.diadoc_password:
            self.client_id = creds.diadoc_client_id
            self.login = creds.diadoc_login
            self.password = creds.diadoc_password
            self.my_box_id = creds.diadoc_my_box_id or DIADOC_MY_BOX_ID
        else:
            self.client_id = DIADOC_CLIENT_ID
            self.login = DIADOC_LOGIN
            self.password = DIADOC_PASSWORD
            self.my_box_id = DIADOC_MY_BOX_ID

        self._credentials_loaded = True

    async def authorize_async(self):
        """Асинхронная авторизация в Diadoc."""
        await self._load_credentials()
        resp = requests.post(
            f"{self.base_url}/V3/Authenticate?type=password",
            json={"login": self.login, "password": self.password},
            headers={"Authorization": f"DiadocAuth ddauth_api_client_id={self.client_id}"},
            timeout=30,
        )
        if resp.status_code != 200:
            raise DiadocException(resp.text)

        self.token = resp.text

    def authorize(self):
        """Синхронная авторизация (устаревший метод, использовать для совместимости)."""
        resp = requests.post(
            f"{self.base_url}/V3/Authenticate?type=password",
            json={"login": self.login, "password": self.password},
            headers={"Authorization": f"DiadocAuth ddauth_api_client_id={self.client_id}"},
            timeout=30,
        )
        if resp.status_code != 200:
            raise DiadocException(resp.text)

        self.token = resp.text

    def get_my_counteragents(self, query):
        return self.get_counteragents(self.my_box_id, query)

    def get_counteragents(self, box_id, query):
        resp = requests.get(
            f"{self.base_url}/V3/GetCounteragents",
            params={
                "myBoxId": box_id,
                "query": query,
            },
            headers={
                "Authorization": f"DiadocAuth ddauth_api_client_id={self.client_id},ddauth_token={self.token}",
                "Accept": "application/json",
            },
            timeout=30,
        )
        if resp.status_code != 200:
            raise DiadocException(resp.text)
        return resp.json()

    def get_counteragents_v2(self, org_id, query):
        resp = requests.get(
            f"{self.base_url}/V2/GetCounteragents",
            params={
                "myOrgId": org_id,
                "query": query,
            },
            headers={
                "Authorization": f"DiadocAuth ddauth_api_client_id={self.client_id},ddauth_token={self.token}",
                "Accept": "application/json",
            },
            timeout=30,
        )
        if resp.status_code != 200:
            raise DiadocException(resp.text)
        return resp.json()

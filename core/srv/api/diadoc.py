import requests

from core.srv.config import DIADOC_CLIENT_ID, DIADOC_LOGIN, DIADOC_MY_BOX_ID, DIADOC_PASSWORD


class DiadocException(Exception):
    """
    Базовое исключение diadoc
    """

    pass


class Diadoc:
    def __init__(self):
        self.token = None
        self.base_url = "https://diadoc-api.kontur.ru"

        self.my_box_id = DIADOC_MY_BOX_ID
        self.client_id = DIADOC_CLIENT_ID
        self.login = DIADOC_LOGIN
        self.password = DIADOC_PASSWORD

        self.authorize()

    def authorize(self):
        # https://developer.kontur.ru/Docs/diadoc-api/http/Authenticate.html

        resp = requests.post(
            f"{self.base_url}/V3/Authenticate?type=password",
            json={"login": self.login, "password": self.password},
            headers={"Authorization": f"DiadocAuth ddauth_api_client_id={self.client_id}"},
        )
        if resp.status_code != 200:
            raise DiadocException(resp.text)

        self.token = resp.text

    def get_my_counteragents(self, query):

        return self.get_counteragents(self.my_box_id, query)

    def get_counteragents(self, box_id, query):
        # https://developer.kontur.ru/Docs/diadoc-api/http/GetCounteragents.html
        print(box_id)
        print(query)
        print(self.client_id)
        print(self.base_url)
        print(self.token)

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
        )
        print(f"DiadocAuth ddauth_api_client_id={self.client_id},ddauth_token={self.token}")
        print(resp.json())
        if resp.status_code != 200:
            raise DiadocException(resp.text)
        return resp.json()

    def get_counteragents_v2(self, org_id, query):
        # https://developer.kontur.ru/Docs/diadoc-api/http/GetCounteragents.html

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
        )
        if resp.status_code != 200:
            raise DiadocException(resp.text)
        return resp.json()

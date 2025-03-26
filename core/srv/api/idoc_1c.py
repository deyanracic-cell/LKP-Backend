import requests

from core.srv.config import IDOC_1C_BASE_URL, IDOC_1C_PASSWORD, IDOC_1C_USER


class IDoc1cException(Exception):
    """Базовая ошибка сервиса СЭД 1С"""


class Idoc1C:

    def check_is_supplier(self, inn):
        resp = requests.get(
            f"{IDOC_1C_BASE_URL}/ExchangePortal/Supplier",
            auth=(IDOC_1C_USER, IDOC_1C_PASSWORD),
            params={"inn": inn},
            timeout=5,
        )
        if resp.status_code != 200:
            raise IDoc1cException(resp.text)

        if "is_supplier=true" in resp.text.replace(" ", ""):
            return True
        return False

    def get_transport_cities(self):
        try:
            resp = requests.get(
                f"{IDOC_1C_BASE_URL}/ExchangePortal/TransportCities",
                auth=(IDOC_1C_USER, IDOC_1C_PASSWORD),
                timeout=5,
            )
        except Exception as e:
            raise IDoc1cException(e)
        if resp.status_code != 200:
            raise IDoc1cException(resp.text)

        return resp.json()

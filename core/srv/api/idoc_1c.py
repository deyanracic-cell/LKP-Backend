import requests

class Idoc1C:

    def __init__(self):
        self._url_base = ...
        self._user = ...

    def get_inn_info(self, inn):
        resp = requests.get(
            f'{self._url_base}/doc_corp_T1/hs/ExchangePortal/Supplier',
            params={'inn': inn}
        )
        return resp.json()

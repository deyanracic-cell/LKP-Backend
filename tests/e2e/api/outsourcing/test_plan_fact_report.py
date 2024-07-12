import json
import httpx

from tests.conftest import EnvData


async def _get_data_from_1c(
        env_data: EnvData,
        client: httpx.AsyncClient,
):
    body = {
        "supplierId": "11508",
        "dateFrom": "2023-05-01T12:12:15",
        "dateTo": "2024-05-29T12:12:15",
        "stores": [
            {"store": "20"}
        ],
        "typeWorks": [
            {"typeWork": "7a91c035-b5b4-11ee-8156-005056911f21"}
        ],
        "cities": [

        ],
        "directions": [

        ]
    }

    response = await client.post('outsourcing/report/plan_fact_divergence', content=json.dumps(body, default=str))

    if response.is_redirect:
        response = await client.send(response.next_request)

    assert response.is_success

    return response


async def test_get_report_data(
        env_data: EnvData,
        client: httpx.AsyncClient):
    r = await _get_data_from_1c(env_data, client)


"""
Модульные тесты для эндпоинтов роутера отчётов мерчендайзинга.
"""

from fastapi.testclient import TestClient


class TestMerchandisingReportRouter:
    """Тестовый класс для эндпоинтов роутера отчётов мерчендайзинга."""

    # def test_get_productivity_report_success(self, test_client: TestClient) -> None:
    #     params = {
    #         "startDate": "2025-10-01",
    #         "endDate": "2025-10-31",
    #         "supplierId": "11508",
    #     }
    #     response = test_client.get("/api/v1.0/report/productivity", params=params)
    #     assert response.status_code == 200
    #
    #     json_response = response.json()
    #     assert "data" in json_response
    #     assert isinstance(json_response["data"], list)
    #
    #     if json_response["data"]:
    #         store = json_response["data"][0]
    #         assert "store" in store
    #         assert "storeName" in store
    #         assert "data" in store
    #         assert isinstance(store["data"], list)
    #
    #         if store["data"]:
    #             item = store["data"][0]
    #             required_fields = {
    #                 "typeOfOperation",
    #                 "merchandiser",
    #                 "merchandiserName",
    #                 "unit",
    #                 "month",
    #                 "date",
    #                 "quantity",
    #                 "skuPerHour",
    #                 "secondsPlan",
    #                 "secondsFact",
    #                 "secondsDivergence",
    #             }
    #             assert required_fields.issubset(item.keys())
    #
    # def test_get_schedule_report_success(self, test_client: TestClient) -> None:
    #     params = {
    #         "startDate": "2022-01-01",
    #         "endDate": "2022-01-31",
    #         "supplierId": "4542",
    #     }
    #     response = test_client.get("/api/v1.0/report/schedules", params=params)
    #     assert response.status_code == 200
    #
    #     json_response = response.json()
    #     assert "data" in json_response
    #     assert isinstance(json_response.get("data", []), list)
    #
    #     if json_response.get("data", []):
    #         item = json_response.get("data", [])[0]
    #         required_fields = {
    #             "merchandiser",
    #             "merchandiserName",
    #             "store",
    #             "storeName",
    #             "responsible",
    #             "schedule",
    #             "totalNumberOfHours",
    #             "productGroups",
    #         }
    #         assert required_fields.issubset(item.keys())
    #
    #         assert isinstance(item["schedule"], list)
    #         if item["schedule"]:
    #             day = item["schedule"][0]
    #             assert "dayNumber" in day
    #             # start и end могут быть null, но ключи должны присутствовать или отсутствовать корректно
    #             # Pydantic допускает их отсутствие, но в ответе они могут быть null

    def test_get_productivity_report_with_merchandiser_and_store_filters(self, test_client: TestClient) -> None:
        params = {
            "startDate": "2025-10-01",
            "endDate": "2025-10-31",
            "merchandiser": ["12345678-1234-5678-1234-567812345678"],
            "store": ["87654321-4321-8765-4321-876543210987"],
            "supplierId": "11508",
        }
        response = test_client.get("/api/v1.0/report/productivity", params=params)
        assert response.status_code == 200
        assert "data" in response.json()

    def test_get_schedule_report_with_filters_as_json_strings(self, test_client: TestClient) -> None:
        params = {
            "startDate": "2025-10-01",
            "endDate": "2025-10-31",
            "merchandiser": '["12345678-1234-5678-1234-567812345678"]',
            "store": '["87654321-4321-8765-4321-876543210987"]',
            "supplierId": "11508",
        }
        response = test_client.get("/api/v1.0/report/schedules", params=params)
        assert response.status_code == 200
        assert "data" in response.json()

    def test_get_productivity_report_missing_required_param(self, test_client: TestClient) -> None:
        params = {"startDate": "2025-10-01", "endDate": "2025-10-31"}
        response = test_client.get("/api/v1.0/report/productivity", params=params)
        assert response.status_code == 422

    def test_get_schedule_report_missing_required_param(self, test_client: TestClient) -> None:
        params = {"startDate": "2025-10-01", "endDate": "2025-10-31"}
        response = test_client.get("/api/v1.0/report/schedules", params=params)
        assert response.status_code == 422

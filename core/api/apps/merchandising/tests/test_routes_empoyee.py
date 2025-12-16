"""
Модульные тесты для эндпоинтов роутера сотрудников мерчендайзинга.
"""

from fastapi.testclient import TestClient


class TestMerchandisingRouter:
    """Тестовый класс для эндпоинтов роутера мерчендайзинга."""

    def test_get_merchandisers_success(self, test_client: TestClient) -> None:
        response = test_client.get("/api/v1.0/merchandisers?supplierId=11508")
        assert response.status_code == 200
        assert "data" in response.json()
        assert "total" in response.json()

    def test_create_merchandiser_success(self, test_client: TestClient, sample_merchandiser_create_body) -> None:
        body = sample_merchandiser_create_body.model_dump(by_alias=True)
        response = test_client.post("/api/v1.0/merchandisers", json=body)
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["fio"] == "Новый Мерчендайзер"

    def test_get_merchandiser_success(self, test_client: TestClient) -> None:
        guid = "12345678-1234-5678-1234-567812345678"
        response = test_client.get(f"/api/v1.0/merchandisers/{guid}?supplierId=11508")
        assert response.status_code == 200
        assert response.json()["data"]["guid"] == guid

    def test_update_merchandiser_success(self, test_client: TestClient, sample_merchandiser_update_body) -> None:
        guid = "12345678-1234-5678-1234-567812345678"
        body = sample_merchandiser_update_body.model_dump(by_alias=True)
        response = test_client.patch(f"/api/v1.0/merchandisers/{guid}", json=body)
        assert response.status_code == 200
        assert response.json()["data"]["fio"] == "Новый Мерчендайзер"

    def test_get_merchandiser_photo_success(self, test_client: TestClient) -> None:
        guid = "12345678-1234-5678-1234-567812345678"
        response = test_client.get(f"/api/v1.0/merchandisers/{guid}/photo?supplierId=11508")
        assert response.status_code == 200
        assert "photo" in response.json()["data"]

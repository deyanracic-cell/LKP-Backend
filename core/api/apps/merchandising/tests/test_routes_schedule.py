"""
Модульные тесты для эндпоинтов роутера графиков и шаблонов графиков мерчендайзинга.
"""

from fastapi.testclient import TestClient


class TestScheduleRouter:

    def test_create_schedule_success(self, test_client: TestClient, sample_schedule_create_body) -> None:
        body = sample_schedule_create_body.model_dump(by_alias=True)
        response = test_client.post("/api/v1.0/schedules", json=body)
        assert response.status_code == 200
        data = response.json()["data"]
        assert "guid" in data
        assert data["guid"] == "sched-12345"

    def test_get_schedule_success(self, test_client: TestClient) -> None:
        schedule_id = "sched-12345"
        response = test_client.get(f"/api/v1.0/schedules/{schedule_id}?supplierId=11508")
        assert response.status_code == 200
        assert response.json()["data"]["guid"] == schedule_id

    def test_update_schedule_success(self, test_client: TestClient, sample_schedule_update_body) -> None:
        schedule_id = "sched-12345"
        body = sample_schedule_update_body.model_dump(by_alias=True)
        response = test_client.patch(f"/api/v1.0/schedules/{schedule_id}", json=body)
        assert response.status_code == 200
        assert response.json()["data"]["guid"] == schedule_id

    def test_get_schedule_templates_success(self, test_client: TestClient) -> None:
        response = test_client.get("/api/v1.0/schedules/templates/list?supplierId=11508")
        assert response.status_code == 200
        assert "data" in response.json()

    def test_create_schedule_template_success(self, test_client: TestClient, sample_template_create_body) -> None:
        body = sample_template_create_body.model_dump(by_alias=True)
        response = test_client.post("/api/v1.0/schedules/templates/create?supplierId=11508", json=body)
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["guid"] == "12345678-1234-5678-1234-567812345678"

    def test_get_schedule_template_success(self, test_client: TestClient) -> None:
        guid = "12345678-1234-5678-1234-567812345678"
        response = test_client.get(f"/api/v1.0/schedules/templates/template/{guid}?supplierId=11508")
        assert response.status_code == 200
        assert response.json()["data"]["guid"] == guid

    def test_update_schedule_template_success(self, test_client: TestClient, sample_template_update_body) -> None:
        guid = "12345678-1234-5678-1234-567812345678"
        body = sample_template_update_body.model_dump(by_alias=True)
        response = test_client.patch(f"/api/v1.0/schedules/templates/template/{guid}?supplierId=11508", json=body)
        assert response.status_code == 200
        data = response.json()["data"]
        assert "workSchedule" in data
        work_schedule = data["workSchedule"]
        assert work_schedule[0]["start"] == "08:00"
        assert work_schedule[0]["end"] == "17:00"

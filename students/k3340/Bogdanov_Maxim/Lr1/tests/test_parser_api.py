from fastapi.testclient import TestClient

from app.api.routers import parser as parser_router


def test_parse_endpoint_calls_parser_service(client: TestClient, auth_headers: dict[str, str], monkeypatch) -> None:
    def fake_call_parser_service(payload):
        return {
            "url": str(payload.url),
            "title": "World Bank Open Data | Data",
            "approach": "http-service",
            "page_id": 12,
        }

    monkeypatch.setattr(parser_router, "call_parser_service", fake_call_parser_service)

    response = client.post(
        "/parser/parse",
        headers=auth_headers,
        json={"url": "https://data.worldbank.org/"},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "World Bank Open Data | Data"
    assert response.json()["page_id"] == 12


def test_parse_endpoint_requires_authentication(client: TestClient) -> None:
    response = client.post("/parser/parse", json={"url": "https://data.worldbank.org/"})

    assert response.status_code == 401


def test_parse_endpoint_rejects_local_urls(client: TestClient, auth_headers: dict[str, str], monkeypatch) -> None:
    def fake_call_parser_service(payload):
        raise AssertionError("parser service must not be called for local URLs")

    monkeypatch.setattr(parser_router, "call_parser_service", fake_call_parser_service)

    response = client.post(
        "/parser/parse",
        headers=auth_headers,
        json={"url": "http://127.0.0.1:8001/health"},
    )

    assert response.status_code == 422


def test_create_parse_task_returns_task_id(client: TestClient, auth_headers: dict[str, str], monkeypatch) -> None:
    class FakeTask:
        id = "task-123"
        status = "PENDING"

    class FakeTaskRunner:
        def delay(self, url: str) -> FakeTask:
            assert url == "https://data.worldbank.org/"
            return FakeTask()

    monkeypatch.setattr(parser_router, "parse_url_task", FakeTaskRunner())

    response = client.post(
        "/parser/tasks",
        headers=auth_headers,
        json={"url": "https://data.worldbank.org/"},
    )

    assert response.status_code == 202
    assert response.json() == {"task_id": "task-123", "status": "PENDING"}


def test_read_parse_task_returns_success_result(client: TestClient, auth_headers: dict[str, str], monkeypatch) -> None:
    class FakeAsyncResult:
        status = "SUCCESS"
        result = {
            "url": "https://example.com/",
            "title": "Example Domain",
            "approach": "http-service",
            "page_id": 1,
        }

        def __init__(self, task_id: str, app) -> None:
            assert task_id == "task-123"
            assert app is parser_router.celery_app

        def successful(self) -> bool:
            return True

        def failed(self) -> bool:
            return False

    monkeypatch.setattr(parser_router, "AsyncResult", FakeAsyncResult)

    response = client.get("/parser/tasks/task-123", headers=auth_headers)

    assert response.status_code == 200
    assert response.json() == {
        "task_id": "task-123",
        "status": "SUCCESS",
        "result": {
            "url": "https://example.com/",
            "title": "Example Domain",
            "approach": "http-service",
            "page_id": 1,
        },
        "error": None,
    }

from fastapi.testclient import TestClient

from parser_service import app as parser_app


def test_parser_service_healthcheck() -> None:
    client = TestClient(parser_app.app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_parser_service_parse_endpoint(monkeypatch) -> None:
    class FakeResult:
        url = "https://data.worldbank.org/"
        title = "World Bank Open Data | Data"
        approach = "http-service"
        page_id = 7

    def fake_parse_and_save(url: str, approach: str) -> FakeResult:
        assert url == "https://data.worldbank.org/"
        assert approach == "http-service"
        return FakeResult()

    monkeypatch.setattr(parser_app, "parse_and_save", fake_parse_and_save)
    client = TestClient(parser_app.app)

    response = client.post("/parse", json={"url": "https://data.worldbank.org/"})

    assert response.status_code == 200
    assert response.json() == {
        "url": "https://data.worldbank.org/",
        "title": "World Bank Open Data | Data",
        "approach": "http-service",
        "page_id": 7,
    }


def test_parser_service_rejects_local_urls(monkeypatch) -> None:
    def fake_parse_and_save(url: str, approach: str):
        raise AssertionError("parser must not be called for local URLs")

    monkeypatch.setattr(parser_app, "parse_and_save", fake_parse_and_save)
    client = TestClient(parser_app.app)

    response = client.post("/parse", json={"url": "http://127.0.0.1:8001/health"})

    assert response.status_code == 422

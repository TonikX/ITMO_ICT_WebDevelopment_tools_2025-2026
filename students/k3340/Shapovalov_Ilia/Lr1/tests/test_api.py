import os

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "tests-secret-key-with-more-than-32-bytes")

from fastapi.testclient import TestClient

from time_manager.infra.persistence.database import Base, engine
from time_manager.presentation.main import app

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
client = TestClient(app)


def auth_headers() -> dict[str, str]:
    payload = {"email": "student@example.com", "full_name": "Student Tester", "password": "strongpass123"}
    client.post("/auth/register", json=payload)
    response = client.post("/auth/login", json={"email": payload["email"], "password": payload["password"]})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_time_manager_flow() -> None:
    headers = auth_headers()

    project = client.post("/projects", json={"title": "Course", "description": "Web labs"}, headers=headers)
    assert project.status_code == 201
    project_id = project.json()["id"]

    task = client.post(
        "/tasks",
        json={"title": "Finish LR1", "project_id": project_id, "priority": "high", "status": "in_progress"},
        headers=headers,
    )
    assert task.status_code == 201
    task_id = task.json()["id"]

    tag = client.post("/tags", json={"name": "fastapi", "color": "#22c55e"}, headers=headers)
    assert tag.status_code == 201

    linked = client.post(
        f"/tasks/{task_id}/tags", json={"tag_id": tag.json()["id"], "note": "main framework"}, headers=headers
    )
    assert linked.status_code == 201
    assert linked.json()["note"] == "main framework"

    entry = client.post(
        "/time-entries",
        json={"task_id": task_id, "minutes_spent": 90, "work_date": "2026-05-08", "comment": "API endpoints"},
        headers=headers,
    )
    assert entry.status_code == 201

    details = client.get(f"/projects/{project_id}", headers=headers)
    assert details.status_code == 200
    assert details.json()["tasks"][0]["task_tags"][0]["tag"]["name"] == "fastapi"

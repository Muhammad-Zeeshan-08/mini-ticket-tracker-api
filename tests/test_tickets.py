"""API tests use an isolated SQLite database for every test."""
from pathlib import Path
import sys

from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.main import create_app


def make_client(tmp_path: Path) -> TestClient:
    return TestClient(create_app(db_path=tmp_path / "test_tickets.db"))


def test_health(tmp_path: Path):
    with make_client(tmp_path) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_list_ticket(tmp_path: Path):
    with make_client(tmp_path) as client:
        created_response = client.post(
            "/tickets",
            json={"title": "Finish assignment", "description": "Implement PATCH", "priority": "high"},
        )
        assert created_response.status_code == 201
        created = created_response.json()
        assert created["status"] == "open"
        assert created["priority"] == "high"

        listed = client.get("/tickets")
    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert listed.json()[0]["id"] == created["id"]


def test_update_ticket_status_and_priority(tmp_path: Path):
    with make_client(tmp_path) as client:
        created = client.post("/tickets", json={"title": "Update me"}).json()
        response = client.patch(
            f"/tickets/{created['id']}",
            json={"status": "in_progress", "priority": "high"},
        )
        assert response.status_code == 200
        assert response.json()["status"] == "in_progress"
        assert response.json()["priority"] == "high"


def test_create_ticket_invalid_priority_returns_422(tmp_path: Path):
    with make_client(tmp_path) as client:
        response = client.post("/tickets", json={"title": "Bad priority", "priority": "critical"})
    assert response.status_code == 422


def test_blank_title_returns_422(tmp_path: Path):
    with make_client(tmp_path) as client:
        response = client.post("/tickets", json={"title": "   "})
    assert response.status_code == 422


def test_invalid_status_returns_422(tmp_path: Path):
    with make_client(tmp_path) as client:
        created = client.post("/tickets", json={"title": "Status test"}).json()
        response = client.patch(f"/tickets/{created['id']}", json={"status": "blocked"})
    assert response.status_code == 422


def test_update_missing_ticket_returns_404(tmp_path: Path):
    with make_client(tmp_path) as client:
        response = client.patch("/tickets/9999", json={"status": "done"})
    assert response.status_code == 404


def test_filter_tickets(tmp_path: Path):
    with make_client(tmp_path) as client:
        client.post("/tickets", json={"title": "Low open", "priority": "low"})
        high = client.post("/tickets", json={"title": "High ticket", "priority": "high"}).json()
        client.patch(f"/tickets/{high['id']}", json={"status": "done"})
        response = client.get("/tickets", params={"status": "done", "priority": "high"})
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "High ticket"


def test_delete_ticket_and_missing_delete(tmp_path: Path):
    with make_client(tmp_path) as client:
        created = client.post("/tickets", json={"title": "Delete me"}).json()
        deleted = client.delete(f"/tickets/{created['id']}")
        missing = client.delete(f"/tickets/{created['id']}")
    assert deleted.status_code == 204
    assert missing.status_code == 404

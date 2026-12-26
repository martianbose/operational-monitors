from datetime import date

from fastapi.testclient import TestClient

from sales_monitor.api import app, repository
from sales_monitor.database import SalesRepository


def client_for(tmp_path):
    store = SalesRepository(tmp_path / "api.db")
    store.initialize()
    app.dependency_overrides[repository] = lambda: store
    return TestClient(app)


def test_opportunity_workflow(tmp_path):
    with client_for(tmp_path) as client:
        response = client.post("/opportunities", json={
            "company": "Northstar", "contact": "Elena Cruz", "email": "elena@example.com",
            "title": "Analytics rollout", "stage": "proposal", "value": 50000,
            "owner": "Maya Chen", "next_follow_up": date.today().isoformat(),
        })
        assert response.status_code == 201
        identifier = response.json()["opportunity_id"]
        assert response.json()["weighted_value"] == 30000
        assert client.patch(f"/opportunities/{identifier}/stage", json={"stage": "won"}).status_code == 200
        summary = client.get("/summary").json()
        assert summary["won_revenue"] == 50000
        assert summary["win_rate"] == 100


def test_dashboard_health_and_export(tmp_path):
    with client_for(tmp_path) as client:
        assert client.get("/").status_code == 200
        assert client.get("/health").json() == {"status": "ok"}
        assert client.get("/opportunities/export.csv").status_code == 200


def test_invalid_stage_is_rejected(tmp_path):
    with client_for(tmp_path) as client:
        response = client.post("/opportunities", json={
            "company": "Company", "contact": "Contact", "email": "c@example.com",
            "title": "A new deal", "stage": "maybe", "value": 1000,
            "owner": "Owner", "next_follow_up": date.today().isoformat(),
        })
        assert response.status_code == 422

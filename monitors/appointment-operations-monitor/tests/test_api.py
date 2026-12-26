from datetime import datetime,timedelta,timezone
from fastapi.testclient import TestClient
from appointment_monitor.api import app,repository
from appointment_monitor.database import AppointmentRepository
from appointment_monitor.models import Provider,Service


def client_for(tmp_path):
    store=AppointmentRepository(tmp_path/"api.db");store.initialize();store.add_provider(Provider("P1","Provider","Advisory"));store.add_service(Service("S1","Session",60,200));app.dependency_overrides[repository]=lambda:store;return TestClient(app)


def test_booking_workflow(tmp_path):
    with client_for(tmp_path) as client:
        starts=(datetime.now(timezone.utc)+timedelta(days=1)).isoformat()
        response=client.post("/appointments",json={"customer":"Customer","email":"c@example.com","provider_id":"P1","service_id":"S1","starts_at":starts})
        assert response.status_code==201
        assert response.json()["status"]=="booked"


def test_double_booking_is_rejected(tmp_path):
    with client_for(tmp_path) as client:
        data={"customer":"Customer","email":"c@example.com","provider_id":"P1","service_id":"S1","starts_at":(datetime.now(timezone.utc)+timedelta(days=1)).isoformat()}
        assert client.post("/appointments",json=data).status_code==201
        assert client.post("/appointments",json={**data,"customer":"Other","email":"o@example.com"}).status_code==409


def test_dashboard_health_and_export(tmp_path):
    with client_for(tmp_path) as client:
        assert client.get("/").status_code==200
        assert client.get("/health").json()=={"status":"ok"}
        assert client.get("/appointments/export.csv").status_code==200

import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from building_energy.api import app, default_repository
from building_energy.database import EnergyRepository


class ApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        repository = EnergyRepository(Path(self.temporary_directory.name) / "api.db")
        repository.initialize()
        app.dependency_overrides[default_repository] = lambda: repository
        self.client = TestClient(app)

    def tearDown(self) -> None:
        app.dependency_overrides.clear()
        self.temporary_directory.cleanup()

    def add_reading(self, minute: int, demand: float, occupied: bool = True) -> None:
        response = self.client.post(
            "/readings",
            json={
                "building_id": "BLDG-API",
                "timestamp": f"2026-07-26T08:{minute:02d}:00Z",
                "demand_kw": demand,
                "occupied": occupied,
            },
        )
        self.assertEqual(response.status_code, 201)

    def test_health(self) -> None:
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})

    def test_root_serves_dashboard(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("GridSight Energy", response.text)

    def test_ingest_list_and_summarize(self) -> None:
        self.add_reading(0, 100)
        self.add_reading(15, 130)
        self.assertEqual(
            self.client.get("/buildings").json(),
            {"buildings": ["BLDG-API"]},
        )
        summary = self.client.get("/buildings/BLDG-API/summary").json()
        self.assertEqual(summary["total_energy_kwh"], 57.5)
        self.assertEqual(summary["peak_demand_kw"], 130)
        self.assertEqual(summary["anomaly_count"], 1)

    def test_duplicate_is_rejected(self) -> None:
        self.add_reading(0, 80)
        response = self.client.post(
            "/readings",
            json={
                "building_id": "BLDG-API",
                "timestamp": "2026-07-26T08:00:00Z",
                "demand_kw": 82,
                "occupied": True,
            },
        )
        self.assertEqual(response.status_code, 409)

    def test_demo_creates_data(self) -> None:
        response = self.client.post("/demo/after-hours-waste")
        self.assertEqual(response.status_code, 201)
        building_id = response.json()["building_id"]
        summary = self.client.get(f"/buildings/{building_id}/summary").json()
        self.assertGreater(summary["anomaly_count"], 0)


if __name__ == "__main__":
    unittest.main()

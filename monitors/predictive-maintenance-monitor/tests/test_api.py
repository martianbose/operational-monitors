import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from predictive_maintenance.api import app, default_repository
from predictive_maintenance.database import SensorRepository


class ApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        repository = SensorRepository(Path(self.temporary_directory.name) / "api.db")
        repository.initialize()
        app.dependency_overrides[default_repository] = lambda: repository
        self.client = TestClient(app)

    def tearDown(self) -> None:
        app.dependency_overrides.clear()
        self.temporary_directory.cleanup()

    def add_reading(
        self, hour: int, vibration: float, temperature: float, current: float
    ) -> None:
        response = self.client.post(
            "/readings",
            json={
                "equipment_id": "MOTOR-API",
                "timestamp": f"2026-07-26T{hour:02d}:00:00Z",
                "vibration_mm_s": vibration,
                "temperature_c": temperature,
                "current_a": current,
            },
        )
        self.assertEqual(response.status_code, 201)

    def test_health(self) -> None:
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})

    def test_root_serves_dashboard(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Machine Sentinel", response.text)

    def test_ingest_list_and_assess(self) -> None:
        self.add_reading(0, 2.2, 58, 12)
        self.add_reading(1, 8, 100, 22)
        self.assertEqual(
            self.client.get("/equipment").json(),
            {"equipment": ["MOTOR-API"]},
        )
        result = self.client.get("/equipment/MOTOR-API/assessment").json()
        self.assertEqual(result["condition"], "critical")
        self.assertEqual(result["maintenance_priority"], "immediate")

    def test_duplicate_is_rejected(self) -> None:
        self.add_reading(0, 2.2, 58, 12)
        response = self.client.post(
            "/readings",
            json={
                "equipment_id": "MOTOR-API",
                "timestamp": "2026-07-26T00:00:00Z",
                "vibration_mm_s": 2.4,
                "temperature_c": 59,
                "current_a": 12.2,
            },
        )
        self.assertEqual(response.status_code, 409)

    def test_demo_creates_critical_overheating_data(self) -> None:
        response = self.client.post("/demo/overheating")
        self.assertEqual(response.status_code, 201)
        equipment_id = response.json()["equipment_id"]
        result = self.client.get(f"/equipment/{equipment_id}/assessment").json()
        self.assertEqual(result["condition"], "critical")


if __name__ == "__main__":
    unittest.main()

import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from predictive_maintenance.database import SensorRepository
from predictive_maintenance.models import SensorReading


class SensorRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.repository = SensorRepository(
            Path(self.temporary_directory.name) / "test.db"
        )
        self.repository.initialize()
        self.start = datetime(2026, 7, 26, tzinfo=timezone.utc)

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_round_trip(self) -> None:
        reading = SensorReading(self.start, "MOTOR-001", 2.2, 58, 12)
        self.repository.add(reading)
        self.assertEqual(self.repository.list_equipment(), ["MOTOR-001"])
        self.assertEqual(self.repository.readings_for("MOTOR-001"), [reading])

    def test_readings_are_sorted(self) -> None:
        readings = [
            SensorReading(self.start + timedelta(hours=1), "MOTOR-001", 3, 60, 13),
            SensorReading(self.start, "MOTOR-001", 2, 58, 12),
        ]
        self.repository.add_many(readings)
        stored = self.repository.readings_for("MOTOR-001")
        self.assertEqual([item.vibration_mm_s for item in stored], [2, 3])


if __name__ == "__main__":
    unittest.main()


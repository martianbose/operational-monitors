import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from building_energy.database import EnergyRepository
from building_energy.models import EnergyReading


class EnergyRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.repository = EnergyRepository(
            Path(self.temporary_directory.name) / "test.db"
        )
        self.repository.initialize()
        self.start = datetime(2026, 7, 26, 8, 0, tzinfo=timezone.utc)

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_round_trip(self) -> None:
        reading = EnergyReading(self.start, "BLDG-001", 82.5, True)
        self.repository.add(reading)
        self.assertEqual(self.repository.list_buildings(), ["BLDG-001"])
        self.assertEqual(self.repository.readings_for("BLDG-001"), [reading])

    def test_readings_are_sorted(self) -> None:
        readings = [
            EnergyReading(self.start + timedelta(minutes=15), "BLDG-001", 90, True),
            EnergyReading(self.start, "BLDG-001", 80, True),
        ]
        self.repository.add_many(readings)
        stored = self.repository.readings_for("BLDG-001")
        self.assertEqual([item.demand_kw for item in stored], [80, 90])


if __name__ == "__main__":
    unittest.main()


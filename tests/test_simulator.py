import unittest
from datetime import datetime, timezone

from building_energy.simulator import simulate


class SimulatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.start = datetime(2026, 7, 26, tzinfo=timezone.utc)

    def test_requested_number_of_readings(self) -> None:
        self.assertEqual(len(simulate(intervals=20, start=self.start)), 20)

    def test_normal_scenario_has_lower_after_hours_demand(self) -> None:
        readings = simulate(intervals=96, scenario="normal", start=self.start)
        occupied = [item.demand_kw for item in readings if item.occupied]
        unoccupied = [item.demand_kw for item in readings if not item.occupied]
        self.assertGreater(sum(occupied) / len(occupied), sum(unoccupied) / len(unoccupied))

    def test_after_hours_waste_exceeds_threshold(self) -> None:
        readings = simulate(intervals=96, scenario="after-hours-waste", start=self.start)
        self.assertTrue(any(not item.occupied and item.demand_kw > 45 for item in readings))

    def test_invalid_scenario_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate(scenario="unknown")


if __name__ == "__main__":
    unittest.main()


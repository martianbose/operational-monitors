import unittest
from datetime import datetime, timezone

from predictive_maintenance.simulator import simulate


class SimulatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.start = datetime(2026, 7, 26, tzinfo=timezone.utc)

    def test_normal_scenario_stays_stable(self) -> None:
        readings = simulate(points=48, scenario="normal", start=self.start)
        self.assertTrue(all(item.vibration_mm_s < 4.5 for item in readings))

    def test_bearing_wear_increases_vibration(self) -> None:
        readings = simulate(points=48, scenario="bearing-wear", start=self.start)
        self.assertGreater(readings[-1].vibration_mm_s, readings[0].vibration_mm_s)
        self.assertGreater(readings[-1].vibration_mm_s, 7)

    def test_overheating_reaches_critical_temperature(self) -> None:
        readings = simulate(points=48, scenario="overheating", start=self.start)
        self.assertGreater(readings[-1].temperature_c, 95)

    def test_invalid_scenario_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate(scenario="unknown")


if __name__ == "__main__":
    unittest.main()


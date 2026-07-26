import unittest
from datetime import datetime, timedelta, timezone

from building_energy.analysis import analyze_readings
from building_energy.models import EnergyReading


class AnalysisTests(unittest.TestCase):
    def setUp(self) -> None:
        self.start = datetime(2026, 7, 26, 8, 0, tzinfo=timezone.utc)

    def reading(self, index: int, demand: float, occupied: bool = True) -> EnergyReading:
        return EnergyReading(
            self.start + timedelta(minutes=index * 15),
            "BLDG-001",
            demand,
            occupied,
        )

    def test_energy_and_cost(self) -> None:
        summary = analyze_readings(
            [self.reading(0, 100), self.reading(1, 80)],
            tariff_per_kwh=0.50,
        )
        self.assertEqual(summary.total_energy_kwh, 45.0)
        self.assertEqual(summary.estimated_cost, 22.5)

    def test_peak_demand(self) -> None:
        summary = analyze_readings([self.reading(0, 80), self.reading(1, 130)])
        self.assertEqual(summary.peak_demand_kw, 130)
        self.assertEqual(summary.peak_timestamp, self.start + timedelta(minutes=15))

    def test_occupied_demand_spike(self) -> None:
        summary = analyze_readings([self.reading(0, 121)])
        self.assertEqual(summary.anomalies[0].kind, "demand-spike")

    def test_after_hours_waste(self) -> None:
        summary = analyze_readings([self.reading(0, 46, occupied=False)])
        self.assertEqual(summary.anomalies[0].kind, "after-hours-waste")

    def test_invalid_inputs_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            analyze_readings([])


if __name__ == "__main__":
    unittest.main()


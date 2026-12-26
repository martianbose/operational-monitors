import unittest
from datetime import datetime, timedelta, timezone

from predictive_maintenance.analysis import assess_equipment
from predictive_maintenance.models import SensorReading


class AssessmentTests(unittest.TestCase):
    def setUp(self) -> None:
        self.start = datetime(2026, 7, 26, tzinfo=timezone.utc)

    def reading(self, index: int, vibration: float, temperature: float, current: float):
        return SensorReading(
            self.start + timedelta(hours=index),
            "MOTOR-001",
            vibration,
            temperature,
            current,
        )

    def test_healthy_equipment(self) -> None:
        result = assess_equipment([self.reading(0, 2.1, 58, 12)])
        self.assertEqual(result.condition, "healthy")
        self.assertEqual(result.health_score, 100)

    def test_warning_reduces_health(self) -> None:
        result = assess_equipment([self.reading(0, 5, 58, 12)])
        self.assertEqual(result.condition, "degrading")
        self.assertEqual(result.events[0].sensor, "vibration")

    def test_critical_reading_requires_immediate_action(self) -> None:
        result = assess_equipment([self.reading(0, 8, 100, 22)])
        self.assertEqual(result.condition, "critical")
        self.assertEqual(result.maintenance_priority, "immediate")

    def test_latest_critical_reading_overrides_healthy_history(self) -> None:
        readings = [self.reading(index, 2, 58, 12) for index in range(20)]
        readings.append(self.reading(20, 2, 100, 12))
        result = assess_equipment(readings)
        self.assertEqual(result.condition, "critical")
        self.assertLess(result.health_score, 60)

    def test_mixed_equipment_is_rejected(self) -> None:
        readings = [
            self.reading(0, 2, 58, 12),
            SensorReading(self.start, "MOTOR-002", 2, 58, 12),
        ]
        with self.assertRaises(ValueError):
            assess_equipment(readings)


if __name__ == "__main__":
    unittest.main()

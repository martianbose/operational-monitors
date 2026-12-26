"""Plain-text health assessment reports."""

from collections.abc import Sequence

from .analysis import assess_equipment
from .models import SensorReading


def health_report(readings: Sequence[SensorReading]) -> str:
    assessment = assess_equipment(readings)
    latest = assessment.latest_reading
    lines = [
        f"Equipment: {assessment.equipment_id}",
        f"Readings: {assessment.reading_count}",
        f"Health score: {assessment.health_score}/100",
        f"Condition: {assessment.condition.upper()}",
        f"Maintenance priority: {assessment.maintenance_priority.upper()}",
        f"Estimated RUL: {assessment.estimated_rul_days[0]}–{assessment.estimated_rul_days[1]} days",
        f"Latest vibration: {latest.vibration_mm_s:.2f} mm/s",
        f"Latest temperature: {latest.temperature_c:.2f}°C",
        f"Latest motor current: {latest.current_a:.2f} A",
        f"Fault events: {len(assessment.events)}",
    ]
    return "\n".join(lines)


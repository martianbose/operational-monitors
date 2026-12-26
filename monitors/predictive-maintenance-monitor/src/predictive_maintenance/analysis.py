"""Explainable baseline equipment health rules."""

from collections.abc import Sequence

from .models import FaultEvent, HealthAssessment, SensorReading


def assess_equipment(readings: Sequence[SensorReading]) -> HealthAssessment:
    if not readings:
        raise ValueError("at least one reading is required")
    equipment_ids = {item.equipment_id for item in readings}
    if len(equipment_ids) != 1:
        raise ValueError("all readings must belong to one equipment item")
    if any(
        item.vibration_mm_s < 0 or item.temperature_c < -100 or item.current_a < 0
        for item in readings
    ):
        raise ValueError("sensor values are outside the supported range")

    ordered = sorted(readings, key=lambda item: item.timestamp)
    events: list[FaultEvent] = []
    penalty = 0

    for reading in ordered:
        penalty += _evaluate(
            events, reading.timestamp, "vibration", reading.vibration_mm_s, 4.5, 7.0
        )
        penalty += _evaluate(
            events, reading.timestamp, "temperature", reading.temperature_c, 80, 95
        )
        penalty += _evaluate(
            events, reading.timestamp, "motor-current", reading.current_a, 16, 20
        )

    health_score = max(0, 100 - round(penalty / len(ordered)))
    latest_is_critical = any(
        event.timestamp == ordered[-1].timestamp and event.severity == "critical"
        for event in events
    )
    if latest_is_critical:
        health_score = min(health_score, 59)
        condition, priority, rul = "critical", "immediate", (0, 14)
    elif health_score >= 85:
        condition, priority, rul = "healthy", "routine", (180, 365)
    elif health_score >= 60:
        condition, priority, rul = "degrading", "schedule", (30, 90)
    else:
        condition, priority, rul = "critical", "immediate", (0, 14)

    return HealthAssessment(
        equipment_id=ordered[0].equipment_id,
        reading_count=len(ordered),
        health_score=health_score,
        condition=condition,
        maintenance_priority=priority,
        estimated_rul_days=rul,
        latest_reading=ordered[-1],
        events=tuple(events),
    )


def _evaluate(
    events: list[FaultEvent],
    timestamp,
    sensor: str,
    value: float,
    warning: float,
    critical: float,
) -> int:
    if value > critical:
        events.append(FaultEvent(timestamp, sensor, value, "critical", critical))
        return 60
    if value > warning:
        events.append(FaultEvent(timestamp, sensor, value, "warning", warning))
        return 25
    return 0

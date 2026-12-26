"""Deterministic industrial equipment sensor simulator."""

import random
from datetime import datetime, timedelta, timezone

from .models import SensorReading


def simulate(
    *,
    equipment_id: str = "MOTOR-DEMO",
    points: int = 48,
    scenario: str = "normal",
    seed: int = 42,
    start: datetime | None = None,
) -> list[SensorReading]:
    if points < 1:
        raise ValueError("points must be at least 1")
    if scenario not in {"normal", "bearing-wear", "overheating"}:
        raise ValueError(f"unsupported scenario: {scenario}")

    rng = random.Random(seed)
    started_at = start or datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    result: list[SensorReading] = []

    for index in range(points):
        progress = index / max(1, points - 1)
        vibration = 2.2
        temperature = 58
        current = 12
        if scenario == "bearing-wear":
            vibration += progress * 6.2
            temperature += progress * 10
            current += progress * 3
        elif scenario == "overheating":
            temperature += progress * 45
            current += progress * 9
            vibration += progress * 1.3

        result.append(
            SensorReading(
                timestamp=started_at + timedelta(hours=index),
                equipment_id=equipment_id,
                vibration_mm_s=round(vibration + rng.uniform(-0.18, 0.18), 2),
                temperature_c=round(temperature + rng.uniform(-1.2, 1.2), 2),
                current_a=round(current + rng.uniform(-0.25, 0.25), 2),
            )
        )
    return result


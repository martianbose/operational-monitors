"""Deterministic interval-meter simulator."""

import random
from datetime import datetime, timedelta, timezone

from .models import EnergyReading


def simulate(
    *,
    building_id: str = "BLDG-DEMO",
    intervals: int = 96,
    interval_minutes: int = 15,
    scenario: str = "normal",
    seed: int = 42,
    start: datetime | None = None,
) -> list[EnergyReading]:
    if intervals < 1:
        raise ValueError("intervals must be at least 1")
    if scenario not in {"normal", "after-hours-waste", "demand-spike"}:
        raise ValueError(f"unsupported scenario: {scenario}")

    rng = random.Random(seed)
    started_at = start or datetime.now(timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    result: list[EnergyReading] = []

    for index in range(intervals):
        timestamp = started_at + timedelta(minutes=index * interval_minutes)
        occupied = 8 <= timestamp.hour < 18
        baseline = 82 if occupied else 25

        if scenario == "after-hours-waste" and not occupied and 20 <= timestamp.hour < 23:
            baseline = 63
        elif scenario == "demand-spike" and occupied and 13 <= timestamp.hour < 14:
            baseline = 142

        result.append(
            EnergyReading(
                timestamp=timestamp,
                building_id=building_id,
                demand_kw=round(baseline + rng.uniform(-4, 4), 2),
                occupied=occupied,
            )
        )
    return result


"""Energy, demand, cost, and operating-rule calculations."""

from collections.abc import Sequence

from .models import EnergyAnomaly, EnergyReading, EnergySummary


def analyze_readings(
    readings: Sequence[EnergyReading],
    *,
    interval_minutes: int = 15,
    tariff_per_kwh: float = 0.50,
    occupied_limit_kw: float = 120.0,
    unoccupied_limit_kw: float = 45.0,
) -> EnergySummary:
    if not readings:
        raise ValueError("at least one reading is required")
    if interval_minutes <= 0:
        raise ValueError("interval_minutes must be positive")
    if tariff_per_kwh < 0:
        raise ValueError("tariff_per_kwh cannot be negative")

    building_ids = {item.building_id for item in readings}
    if len(building_ids) != 1:
        raise ValueError("all readings must belong to one building")
    if any(item.demand_kw < 0 for item in readings):
        raise ValueError("demand_kw cannot be negative")

    ordered = sorted(readings, key=lambda item: item.timestamp)
    interval_hours = interval_minutes / 60
    total_energy = sum(item.demand_kw * interval_hours for item in ordered)
    peak = max(ordered, key=lambda item: item.demand_kw)
    anomalies: list[EnergyAnomaly] = []

    for reading in ordered:
        threshold = occupied_limit_kw if reading.occupied else unoccupied_limit_kw
        if reading.demand_kw > threshold:
            anomalies.append(
                EnergyAnomaly(
                    timestamp=reading.timestamp,
                    building_id=reading.building_id,
                    demand_kw=reading.demand_kw,
                    kind="demand-spike" if reading.occupied else "after-hours-waste",
                    threshold_kw=threshold,
                )
            )

    return EnergySummary(
        building_id=ordered[0].building_id,
        reading_count=len(ordered),
        total_energy_kwh=round(total_energy, 2),
        estimated_cost=round(total_energy * tariff_per_kwh, 2),
        peak_demand_kw=peak.demand_kw,
        peak_timestamp=peak.timestamp,
        anomalies=tuple(anomalies),
    )


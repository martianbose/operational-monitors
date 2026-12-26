"""Plain-text building energy reports."""

from collections.abc import Sequence

from .analysis import analyze_readings
from .models import EnergyReading


def energy_report(
    readings: Sequence[EnergyReading],
    *,
    interval_minutes: int = 15,
    tariff_per_kwh: float = 0.50,
) -> str:
    summary = analyze_readings(
        readings,
        interval_minutes=interval_minutes,
        tariff_per_kwh=tariff_per_kwh,
    )
    lines = [
        f"Building: {summary.building_id}",
        f"Readings: {summary.reading_count}",
        f"Energy: {summary.total_energy_kwh:.2f} kWh",
        f"Estimated cost: RM {summary.estimated_cost:.2f}",
        f"Peak demand: {summary.peak_demand_kw:.2f} kW",
        f"Peak time: {summary.peak_timestamp.isoformat()}",
        f"Anomalies: {len(summary.anomalies)}",
    ]
    for index, anomaly in enumerate(summary.anomalies, start=1):
        lines.append(
            f"  {index}. {anomaly.kind} at {anomaly.timestamp.isoformat()} "
            f"({anomaly.demand_kw:.2f} kW)"
        )
    return "\n".join(lines)


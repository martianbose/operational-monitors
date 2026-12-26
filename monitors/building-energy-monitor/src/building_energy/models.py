"""Domain models for energy readings and detected anomalies."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class EnergyReading:
    timestamp: datetime
    building_id: str
    demand_kw: float
    occupied: bool


@dataclass(frozen=True, slots=True)
class EnergyAnomaly:
    timestamp: datetime
    building_id: str
    demand_kw: float
    kind: str
    threshold_kw: float


@dataclass(frozen=True, slots=True)
class EnergySummary:
    building_id: str
    reading_count: int
    total_energy_kwh: float
    estimated_cost: float
    peak_demand_kw: float
    peak_timestamp: datetime
    anomalies: tuple[EnergyAnomaly, ...]


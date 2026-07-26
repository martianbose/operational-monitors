"""Domain models for equipment sensor readings and health assessments."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class SensorReading:
    timestamp: datetime
    equipment_id: str
    vibration_mm_s: float
    temperature_c: float
    current_a: float


@dataclass(frozen=True, slots=True)
class FaultEvent:
    timestamp: datetime
    sensor: str
    value: float
    severity: str
    threshold: float


@dataclass(frozen=True, slots=True)
class HealthAssessment:
    equipment_id: str
    reading_count: int
    health_score: int
    condition: str
    maintenance_priority: str
    estimated_rul_days: tuple[int, int]
    latest_reading: SensorReading
    events: tuple[FaultEvent, ...]


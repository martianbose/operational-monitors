from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class Provider:
    provider_id: str
    name: str
    specialty: str


@dataclass(frozen=True, slots=True)
class Service:
    service_id: str
    name: str
    duration_minutes: int
    price: float


@dataclass(frozen=True, slots=True)
class Appointment:
    appointment_id: str
    customer: str
    email: str
    provider_id: str
    service_id: str
    starts_at: datetime
    status: str
    created_at: datetime

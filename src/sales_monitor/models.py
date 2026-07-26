from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True, slots=True)
class Opportunity:
    opportunity_id: str
    company: str
    contact: str
    email: str
    title: str
    stage: str
    value: float
    probability: int
    owner: str
    next_follow_up: date
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True, slots=True)
class OpportunityInsight:
    opportunity: Opportunity
    weighted_value: float
    follow_up_status: str
    days_until_follow_up: int

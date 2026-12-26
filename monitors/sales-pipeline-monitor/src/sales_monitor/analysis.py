from datetime import date

from .models import Opportunity, OpportunityInsight

STAGE_PROBABILITY = {
    "lead": 10,
    "qualified": 30,
    "proposal": 60,
    "negotiation": 80,
    "won": 100,
    "lost": 0,
}


def analyze(opportunity: Opportunity, today: date | None = None) -> OpportunityInsight:
    current = today or date.today()
    days = (opportunity.next_follow_up - current).days
    if opportunity.stage in {"won", "lost"}:
        follow_up_status = "complete"
    elif days < 0:
        follow_up_status = "overdue"
    elif days <= 2:
        follow_up_status = "due-soon"
    else:
        follow_up_status = "scheduled"
    return OpportunityInsight(
        opportunity,
        round(opportunity.value * opportunity.probability / 100, 2),
        follow_up_status,
        days,
    )

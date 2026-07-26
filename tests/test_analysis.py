from datetime import date, datetime, timezone

from sales_monitor.analysis import analyze
from sales_monitor.models import Opportunity


def opportunity(follow_up, stage="proposal", probability=60):
    now = datetime.now(timezone.utc)
    return Opportunity("O-1", "Company", "Contact", "c@example.com", "Deal", stage, 10000, probability, "Owner", follow_up, now, now)


def test_weighted_value_and_overdue_followup():
    today = date(2026, 7, 26)
    result = analyze(opportunity(date(2026, 7, 25)), today)
    assert result.weighted_value == 6000
    assert result.follow_up_status == "overdue"


def test_closed_deal_needs_no_followup():
    today = date(2026, 7, 26)
    assert analyze(opportunity(today, "won", 100), today).follow_up_status == "complete"

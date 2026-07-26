from datetime import datetime,timezone
from appointment_monitor.analysis import dashboard_summary
from appointment_monitor.models import Appointment,Provider,Service


def test_summary_calculates_revenue_and_utilization():
    now=datetime.now(timezone.utc)
    provider=Provider("P1","Provider","Advisory");service=Service("S1","Session",60,200)
    appointment=Appointment("A1","Customer","c@example.com","P1","S1",now,"confirmed",now)
    result=dashboard_summary([appointment],[provider],[service],now.date())
    assert result["revenue_today"]==200
    assert result["providers"][0]["utilization_percent"]==12.5


def test_no_show_rate():
    now=datetime.now(timezone.utc);provider=Provider("P1","Provider","Advisory");service=Service("S1","Session",60,200)
    rows=[Appointment("A1","C","c@example.com","P1","S1",now,"completed",now),Appointment("A2","D","d@example.com","P1","S1",now,"no-show",now)]
    assert dashboard_summary(rows,[provider],[service],now.date())["no_show_rate"]==50

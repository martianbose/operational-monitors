from collections import defaultdict
from datetime import date
from .models import Appointment, Provider, Service


def dashboard_summary(appointments: list[Appointment], providers: list[Provider], services: list[Service], day: date | None = None) -> dict[str, object]:
    target = day or date.today()
    service_map = {x.service_id: x for x in services}
    todays = [x for x in appointments if x.starts_at.date() == target]
    revenue_statuses = {"booked", "confirmed", "completed"}
    revenue = sum(service_map[x.service_id].price for x in todays if x.status in revenue_statuses)
    booked_minutes = defaultdict(int)
    for item in todays:
        if item.status in revenue_statuses:
            booked_minutes[item.provider_id] += service_map[item.service_id].duration_minutes
    provider_rows = []
    for provider in providers:
        minutes = booked_minutes[provider.provider_id]
        provider_rows.append({"provider_id": provider.provider_id, "name": provider.name, "specialty": provider.specialty, "booked_minutes": minutes, "utilization_percent": round(minutes / 480 * 100, 1), "appointment_count": sum(x.provider_id == provider.provider_id for x in todays)})
    completed = [x for x in appointments if x.status in {"completed", "no-show"}]
    no_shows = sum(x.status == "no-show" for x in completed)
    return {"appointments_today": len(todays), "confirmed_today": sum(x.status == "confirmed" for x in todays), "completed_today": sum(x.status == "completed" for x in todays), "cancelled_today": sum(x.status == "cancelled" for x in todays), "revenue_today": round(revenue, 2), "no_show_rate": round(no_shows / len(completed) * 100, 1) if completed else 0, "providers": provider_rows}

from datetime import datetime, timedelta, timezone
from .database import AppointmentRepository
from .models import Appointment, Provider, Service


def seed_demo(store: AppointmentRepository) -> int:
    if store.providers():
        return 0
    for item in (Provider("PRV-101","Maya Chen","Consultation"),Provider("PRV-102","Jon Bell","Technical Service"),Provider("PRV-103","Amir Khan","Advisory"),Provider("PRV-104","Sofia Patel","Assessment")):
        store.add_provider(item)
    for item in (Service("SRV-1","Initial consultation",60,180),Service("SRV-2","Follow-up session",30,95),Service("SRV-3","Technical assessment",90,260),Service("SRV-4","Strategy session",60,220)):
        store.add_service(item)
    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    start = now.replace(hour=8)
    rows = (
        ("APT-5008","Alicia Morgan","alicia@example.com","PRV-101","SRV-1",1,"confirmed"),
        ("APT-5007","Leon Tan","leon@example.com","PRV-102","SRV-3",2,"confirmed"),
        ("APT-5006","Priya Nair","priya@example.com","PRV-103","SRV-4",3,"completed"),
        ("APT-5005","Daniel Reed","daniel@example.com","PRV-104","SRV-2",4,"booked"),
        ("APT-5004","Sofia Lim","sofia@example.com","PRV-101","SRV-2",5,"cancelled"),
        ("APT-5003","Marcus Lee","marcus@example.com","PRV-102","SRV-2",6,"confirmed"),
        ("APT-5002","Nora Evans","nora@example.com","PRV-103","SRV-1",-24,"no-show"),
    )
    for identifier, customer, email, provider, service, offset, status in rows:
        store.add_appointment(Appointment(identifier, customer, email, provider, service, start + timedelta(hours=offset), status, now))
    return len(rows)

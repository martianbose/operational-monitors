from datetime import datetime,timezone
from appointment_monitor.database import AppointmentRepository
from appointment_monitor.models import Appointment,Provider,Service


def test_repository_stores_booking_records(tmp_path):
    store=AppointmentRepository(tmp_path/"appointments.db");store.initialize();store.add_provider(Provider("P1","Provider","Advisory"));store.add_service(Service("S1","Session",60,200));now=datetime.now(timezone.utc);store.add_appointment(Appointment("A1","Customer","c@example.com","P1","S1",now,"booked",now))
    assert store.appointments()[0].customer=="Customer"

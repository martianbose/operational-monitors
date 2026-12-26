import sqlite3
from datetime import datetime
from pathlib import Path
from .models import Appointment, Provider, Service


class AppointmentRepository:
    def __init__(self, path: str | Path = "appointments.db") -> None:
        self.path = str(path)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS providers (
                    provider_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    specialty TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS services (
                    service_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    duration_minutes INTEGER NOT NULL CHECK (duration_minutes > 0),
                    price REAL NOT NULL CHECK (price >= 0)
                );
                CREATE TABLE IF NOT EXISTS appointments (
                    appointment_id TEXT PRIMARY KEY,
                    customer TEXT NOT NULL,
                    email TEXT NOT NULL,
                    provider_id TEXT NOT NULL REFERENCES providers(provider_id),
                    service_id TEXT NOT NULL REFERENCES services(service_id),
                    starts_at TEXT NOT NULL,
                    status TEXT NOT NULL CHECK (status IN ('booked','confirmed','completed','cancelled','no-show')),
                    created_at TEXT NOT NULL,
                    UNIQUE(provider_id, starts_at)
                );
                CREATE INDEX IF NOT EXISTS appointment_start_status
                    ON appointments (starts_at, status);
                """
            )

    def add_provider(self, item: Provider) -> None:
        with self.connect() as connection:
            connection.execute("INSERT INTO providers VALUES (?, ?, ?)", (item.provider_id, item.name, item.specialty))

    def add_service(self, item: Service) -> None:
        with self.connect() as connection:
            connection.execute("INSERT INTO services VALUES (?, ?, ?, ?)", (item.service_id, item.name, item.duration_minutes, item.price))

    def add_appointment(self, item: Appointment) -> None:
        with self.connect() as connection:
            connection.execute("INSERT INTO appointments VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (item.appointment_id, item.customer, item.email, item.provider_id, item.service_id, item.starts_at.isoformat(), item.status, item.created_at.isoformat()))

    def providers(self) -> list[Provider]:
        with self.connect() as connection:
            rows = connection.execute("SELECT * FROM providers ORDER BY name").fetchall()
        return [Provider(x["provider_id"], x["name"], x["specialty"]) for x in rows]

    def services(self) -> list[Service]:
        with self.connect() as connection:
            rows = connection.execute("SELECT * FROM services ORDER BY name").fetchall()
        return [Service(x["service_id"], x["name"], int(x["duration_minutes"]), float(x["price"])) for x in rows]

    def appointments(self) -> list[Appointment]:
        with self.connect() as connection:
            rows = connection.execute("SELECT * FROM appointments ORDER BY starts_at").fetchall()
        return [Appointment(x["appointment_id"], x["customer"], x["email"], x["provider_id"], x["service_id"], datetime.fromisoformat(x["starts_at"]), x["status"], datetime.fromisoformat(x["created_at"])) for x in rows]

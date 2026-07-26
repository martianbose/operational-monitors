"""SQLite persistence for equipment sensor readings."""

import sqlite3
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path

from .models import SensorReading


class SensorRepository:
    def __init__(self, database_path: str | Path = "predictive_maintenance.db") -> None:
        self.database_path = str(database_path)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS sensor_readings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    equipment_id TEXT NOT NULL,
                    recorded_at TEXT NOT NULL,
                    vibration_mm_s REAL NOT NULL CHECK (vibration_mm_s >= 0),
                    temperature_c REAL NOT NULL,
                    current_a REAL NOT NULL CHECK (current_a >= 0),
                    UNIQUE (equipment_id, recorded_at)
                )
                """
            )
            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS sensor_equipment_time
                ON sensor_readings (equipment_id, recorded_at)
                """
            )

    def add(self, reading: SensorReading) -> int:
        with self.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO sensor_readings
                    (equipment_id, recorded_at, vibration_mm_s, temperature_c, current_a)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    reading.equipment_id,
                    reading.timestamp.isoformat(),
                    reading.vibration_mm_s,
                    reading.temperature_c,
                    reading.current_a,
                ),
            )
            return int(cursor.lastrowid)

    def add_many(self, readings: Iterable[SensorReading]) -> int:
        rows = [
            (
                item.equipment_id,
                item.timestamp.isoformat(),
                item.vibration_mm_s,
                item.temperature_c,
                item.current_a,
            )
            for item in readings
        ]
        with self.connect() as connection:
            connection.executemany(
                """
                INSERT INTO sensor_readings
                    (equipment_id, recorded_at, vibration_mm_s, temperature_c, current_a)
                VALUES (?, ?, ?, ?, ?)
                """,
                rows,
            )
        return len(rows)

    def list_equipment(self) -> list[str]:
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT DISTINCT equipment_id
                FROM sensor_readings
                ORDER BY equipment_id
                """
            ).fetchall()
        return [str(row["equipment_id"]) for row in rows]

    def readings_for(self, equipment_id: str) -> list[SensorReading]:
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT equipment_id, recorded_at, vibration_mm_s, temperature_c, current_a
                FROM sensor_readings
                WHERE equipment_id = ?
                ORDER BY recorded_at
                """,
                (equipment_id,),
            ).fetchall()
        return [
            SensorReading(
                timestamp=datetime.fromisoformat(row["recorded_at"]),
                equipment_id=row["equipment_id"],
                vibration_mm_s=float(row["vibration_mm_s"]),
                temperature_c=float(row["temperature_c"]),
                current_a=float(row["current_a"]),
            )
            for row in rows
        ]


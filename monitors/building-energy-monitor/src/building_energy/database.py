"""SQLite persistence for interval energy readings."""

import sqlite3
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path

from .models import EnergyReading


class EnergyRepository:
    def __init__(self, database_path: str | Path = "building_energy.db") -> None:
        self.database_path = str(database_path)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS energy_readings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    building_id TEXT NOT NULL,
                    recorded_at TEXT NOT NULL,
                    demand_kw REAL NOT NULL CHECK (demand_kw >= 0),
                    occupied INTEGER NOT NULL CHECK (occupied IN (0, 1)),
                    UNIQUE (building_id, recorded_at)
                )
                """
            )
            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS energy_building_time
                ON energy_readings (building_id, recorded_at)
                """
            )

    def add(self, reading: EnergyReading) -> int:
        with self.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO energy_readings
                    (building_id, recorded_at, demand_kw, occupied)
                VALUES (?, ?, ?, ?)
                """,
                (
                    reading.building_id,
                    reading.timestamp.isoformat(),
                    reading.demand_kw,
                    int(reading.occupied),
                ),
            )
            return int(cursor.lastrowid)

    def add_many(self, readings: Iterable[EnergyReading]) -> int:
        rows = [
            (
                item.building_id,
                item.timestamp.isoformat(),
                item.demand_kw,
                int(item.occupied),
            )
            for item in readings
        ]
        with self.connect() as connection:
            connection.executemany(
                """
                INSERT INTO energy_readings
                    (building_id, recorded_at, demand_kw, occupied)
                VALUES (?, ?, ?, ?)
                """,
                rows,
            )
        return len(rows)

    def list_buildings(self) -> list[str]:
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT DISTINCT building_id
                FROM energy_readings
                ORDER BY building_id
                """
            ).fetchall()
        return [str(row["building_id"]) for row in rows]

    def readings_for(self, building_id: str) -> list[EnergyReading]:
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT building_id, recorded_at, demand_kw, occupied
                FROM energy_readings
                WHERE building_id = ?
                ORDER BY recorded_at
                """,
                (building_id,),
            ).fetchall()
        return [
            EnergyReading(
                timestamp=datetime.fromisoformat(row["recorded_at"]),
                building_id=row["building_id"],
                demand_kw=float(row["demand_kw"]),
                occupied=bool(row["occupied"]),
            )
            for row in rows
        ]


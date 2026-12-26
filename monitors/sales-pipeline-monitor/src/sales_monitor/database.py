import sqlite3
from datetime import date, datetime
from pathlib import Path

from .models import Opportunity


class SalesRepository:
    def __init__(self, database_path: str | Path = "sales_pipeline.db") -> None:
        self.database_path = str(database_path)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS opportunities (
                    opportunity_id TEXT PRIMARY KEY,
                    company TEXT NOT NULL,
                    contact TEXT NOT NULL,
                    email TEXT NOT NULL,
                    title TEXT NOT NULL,
                    stage TEXT NOT NULL CHECK (stage IN ('lead','qualified','proposal','negotiation','won','lost')),
                    value REAL NOT NULL CHECK (value >= 0),
                    probability INTEGER NOT NULL CHECK (probability BETWEEN 0 AND 100),
                    owner TEXT NOT NULL,
                    next_follow_up TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS opportunity_stage_followup
                    ON opportunities (stage, next_follow_up);
                """
            )

    def add(self, item: Opportunity) -> None:
        with self.connect() as connection:
            connection.execute(
                """INSERT INTO opportunities VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    item.opportunity_id, item.company, item.contact, item.email, item.title,
                    item.stage, item.value, item.probability, item.owner,
                    item.next_follow_up.isoformat(), item.created_at.isoformat(),
                    item.updated_at.isoformat(),
                ),
            )

    def list(self) -> list[Opportunity]:
        with self.connect() as connection:
            rows = connection.execute("SELECT * FROM opportunities ORDER BY updated_at DESC").fetchall()
        return [self._opportunity(row) for row in rows]

    def update_stage(self, opportunity_id: str, stage: str, probability: int, updated_at: datetime) -> Opportunity:
        with self.connect() as connection:
            cursor = connection.execute(
                "UPDATE opportunities SET stage=?, probability=?, updated_at=? WHERE opportunity_id=?",
                (stage, probability, updated_at.isoformat(), opportunity_id),
            )
            if cursor.rowcount == 0:
                raise KeyError(opportunity_id)
            row = connection.execute("SELECT * FROM opportunities WHERE opportunity_id=?", (opportunity_id,)).fetchone()
        return self._opportunity(row)

    @staticmethod
    def _opportunity(row: sqlite3.Row) -> Opportunity:
        return Opportunity(
            row["opportunity_id"], row["company"], row["contact"], row["email"],
            row["title"], row["stage"], float(row["value"]), int(row["probability"]),
            row["owner"], date.fromisoformat(row["next_follow_up"]),
            datetime.fromisoformat(row["created_at"]), datetime.fromisoformat(row["updated_at"]),
        )

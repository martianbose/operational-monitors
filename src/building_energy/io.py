"""CSV input helpers."""

import csv
from datetime import datetime
from pathlib import Path

from .models import EnergyReading


def read_csv(path: str | Path) -> list[EnergyReading]:
    with Path(path).open(newline="", encoding="utf-8") as handle:
        rows = csv.DictReader(handle)
        required = {"timestamp", "building_id", "demand_kw", "occupied"}
        if not required.issubset(rows.fieldnames or []):
            raise ValueError(f"CSV must contain columns: {', '.join(sorted(required))}")
        return [
            EnergyReading(
                timestamp=datetime.fromisoformat(row["timestamp"]),
                building_id=row["building_id"],
                demand_kw=float(row["demand_kw"]),
                occupied=row["occupied"].strip().lower() in {"true", "1", "yes"},
            )
            for row in rows
        ]


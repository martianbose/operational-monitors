"""CSV input for industrial sensor readings."""

import csv
from datetime import datetime
from pathlib import Path

from .models import SensorReading


def read_csv(path: str | Path) -> list[SensorReading]:
    with Path(path).open(newline="", encoding="utf-8") as handle:
        rows = csv.DictReader(handle)
        required = {
            "timestamp", "equipment_id", "vibration_mm_s", "temperature_c", "current_a"
        }
        if not required.issubset(rows.fieldnames or []):
            raise ValueError(f"CSV must contain columns: {', '.join(sorted(required))}")
        return [
            SensorReading(
                timestamp=datetime.fromisoformat(row["timestamp"]),
                equipment_id=row["equipment_id"],
                vibration_mm_s=float(row["vibration_mm_s"]),
                temperature_c=float(row["temperature_c"]),
                current_a=float(row["current_a"]),
            )
            for row in rows
        ]


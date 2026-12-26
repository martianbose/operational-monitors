"""FastAPI service for industrial sensor ingestion and health assessment."""

import os
import sqlite3
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .analysis import assess_equipment
from .database import SensorRepository
from .models import SensorReading
from .simulator import simulate


class ReadingInput(BaseModel):
    equipment_id: str = Field(min_length=1, max_length=100)
    timestamp: datetime
    vibration_mm_s: float = Field(ge=0, le=1000)
    temperature_c: float = Field(ge=-100, le=1000)
    current_a: float = Field(ge=0, le=100000)


class ReadingOutput(ReadingInput):
    pass


class FaultOutput(BaseModel):
    timestamp: datetime
    sensor: str
    value: float
    severity: str
    threshold: float


class AssessmentOutput(BaseModel):
    equipment_id: str
    reading_count: int
    health_score: int
    condition: str
    maintenance_priority: str
    estimated_rul_min_days: int
    estimated_rul_max_days: int
    latest_reading: ReadingOutput
    fault_event_count: int
    events: list[FaultOutput]


def default_repository() -> SensorRepository:
    path = Path(os.environ.get("PREDICTIVE_MAINTENANCE_DB", "predictive_maintenance.db"))
    repository = SensorRepository(path)
    repository.initialize()
    return repository


@asynccontextmanager
async def lifespan(_: FastAPI):
    default_repository().initialize()
    yield


app = FastAPI(
    title="Predictive Maintenance Monitor API",
    version="0.2.0",
    description="Store equipment sensor readings and evaluate machine health.",
    lifespan=lifespan,
)
web_directory = Path(__file__).with_name("web")
app.mount("/assets", StaticFiles(directory=web_directory), name="assets")


@app.get("/", response_class=FileResponse)
def root() -> FileResponse:
    return FileResponse(web_directory / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/readings", response_model=ReadingOutput, status_code=201)
def create_reading(
    payload: ReadingInput,
    repository: SensorRepository = Depends(default_repository),
) -> ReadingOutput:
    reading = SensorReading(
        timestamp=payload.timestamp,
        equipment_id=payload.equipment_id,
        vibration_mm_s=payload.vibration_mm_s,
        temperature_c=payload.temperature_c,
        current_a=payload.current_a,
    )
    try:
        repository.add(reading)
    except sqlite3.IntegrityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A reading already exists for this equipment and timestamp.",
        ) from error
    return ReadingOutput(**payload.model_dump())


@app.get("/equipment")
def list_equipment(
    repository: SensorRepository = Depends(default_repository),
) -> dict[str, list[str]]:
    return {"equipment": repository.list_equipment()}


@app.get("/equipment/{equipment_id}/readings", response_model=list[ReadingOutput])
def equipment_readings(
    equipment_id: str,
    repository: SensorRepository = Depends(default_repository),
) -> list[ReadingOutput]:
    readings = repository.readings_for(equipment_id)
    if not readings:
        raise HTTPException(status_code=404, detail="Equipment not found.")
    return [
        ReadingOutput(
            equipment_id=item.equipment_id,
            timestamp=item.timestamp,
            vibration_mm_s=item.vibration_mm_s,
            temperature_c=item.temperature_c,
            current_a=item.current_a,
        )
        for item in readings
    ]


@app.get("/equipment/{equipment_id}/assessment", response_model=AssessmentOutput)
def equipment_assessment(
    equipment_id: str,
    repository: SensorRepository = Depends(default_repository),
) -> AssessmentOutput:
    readings = repository.readings_for(equipment_id)
    if not readings:
        raise HTTPException(status_code=404, detail="Equipment not found.")
    assessment = assess_equipment(readings)
    latest = assessment.latest_reading
    return AssessmentOutput(
        equipment_id=assessment.equipment_id,
        reading_count=assessment.reading_count,
        health_score=assessment.health_score,
        condition=assessment.condition,
        maintenance_priority=assessment.maintenance_priority,
        estimated_rul_min_days=assessment.estimated_rul_days[0],
        estimated_rul_max_days=assessment.estimated_rul_days[1],
        latest_reading=ReadingOutput(
            equipment_id=latest.equipment_id,
            timestamp=latest.timestamp,
            vibration_mm_s=latest.vibration_mm_s,
            temperature_c=latest.temperature_c,
            current_a=latest.current_a,
        ),
        fault_event_count=len(assessment.events),
        events=[
            FaultOutput(
                timestamp=item.timestamp,
                sensor=item.sensor,
                value=item.value,
                severity=item.severity,
                threshold=item.threshold,
            )
            for item in assessment.events
        ],
    )


@app.post("/demo/{scenario}", status_code=201)
def create_demo(
    scenario: str,
    repository: SensorRepository = Depends(default_repository),
) -> dict[str, object]:
    if scenario not in {"normal", "bearing-wear", "overheating"}:
        raise HTTPException(status_code=422, detail="Unsupported demo scenario.")
    identifier = datetime.now(timezone.utc).strftime("%H%M%S")
    equipment_id = f"DEMO-{scenario.upper()}-{identifier}"
    readings = simulate(
        equipment_id=equipment_id,
        points=48,
        scenario=scenario,
        start=datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0),
    )
    repository.add_many(readings)
    return {
        "equipment_id": equipment_id,
        "scenario": scenario,
        "readings_created": len(readings),
    }

"""FastAPI service for building energy ingestion and analysis."""

import os
import sqlite3
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .analysis import analyze_readings
from .database import EnergyRepository
from .models import EnergyReading
from .simulator import simulate


class ReadingInput(BaseModel):
    building_id: str = Field(min_length=1, max_length=100)
    timestamp: datetime
    demand_kw: float = Field(ge=0, le=100000)
    occupied: bool


class ReadingOutput(ReadingInput):
    pass


class AnomalyOutput(BaseModel):
    timestamp: datetime
    demand_kw: float
    kind: str
    threshold_kw: float


class SummaryOutput(BaseModel):
    building_id: str
    reading_count: int
    total_energy_kwh: float
    estimated_cost: float
    peak_demand_kw: float
    peak_timestamp: datetime
    anomaly_count: int
    anomalies: list[AnomalyOutput]


def default_repository() -> EnergyRepository:
    path = Path(os.environ.get("BUILDING_ENERGY_DB", "building_energy.db"))
    repository = EnergyRepository(path)
    repository.initialize()
    return repository


@asynccontextmanager
async def lifespan(_: FastAPI):
    default_repository().initialize()
    yield


app = FastAPI(
    title="Building Energy Monitor API",
    version="0.2.0",
    description="Store interval meter readings and analyze building energy performance.",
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
    repository: EnergyRepository = Depends(default_repository),
) -> ReadingOutput:
    reading = EnergyReading(
        timestamp=payload.timestamp,
        building_id=payload.building_id,
        demand_kw=payload.demand_kw,
        occupied=payload.occupied,
    )
    try:
        repository.add(reading)
    except sqlite3.IntegrityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A reading already exists for this building and timestamp.",
        ) from error
    return ReadingOutput(**payload.model_dump())


@app.get("/buildings")
def list_buildings(
    repository: EnergyRepository = Depends(default_repository),
) -> dict[str, list[str]]:
    return {"buildings": repository.list_buildings()}


@app.get("/buildings/{building_id}/readings", response_model=list[ReadingOutput])
def building_readings(
    building_id: str,
    repository: EnergyRepository = Depends(default_repository),
) -> list[ReadingOutput]:
    readings = repository.readings_for(building_id)
    if not readings:
        raise HTTPException(status_code=404, detail="Building not found.")
    return [
        ReadingOutput(
            building_id=item.building_id,
            timestamp=item.timestamp,
            demand_kw=item.demand_kw,
            occupied=item.occupied,
        )
        for item in readings
    ]


@app.get("/buildings/{building_id}/summary", response_model=SummaryOutput)
def building_summary(
    building_id: str,
    interval_minutes: int = Query(default=15, gt=0),
    tariff_per_kwh: float = Query(default=0.50, ge=0),
    occupied_limit_kw: float = Query(default=120, ge=0),
    unoccupied_limit_kw: float = Query(default=45, ge=0),
    repository: EnergyRepository = Depends(default_repository),
) -> SummaryOutput:
    readings = repository.readings_for(building_id)
    if not readings:
        raise HTTPException(status_code=404, detail="Building not found.")
    summary = analyze_readings(
        readings,
        interval_minutes=interval_minutes,
        tariff_per_kwh=tariff_per_kwh,
        occupied_limit_kw=occupied_limit_kw,
        unoccupied_limit_kw=unoccupied_limit_kw,
    )
    return SummaryOutput(
        building_id=summary.building_id,
        reading_count=summary.reading_count,
        total_energy_kwh=summary.total_energy_kwh,
        estimated_cost=summary.estimated_cost,
        peak_demand_kw=summary.peak_demand_kw,
        peak_timestamp=summary.peak_timestamp,
        anomaly_count=len(summary.anomalies),
        anomalies=[
            AnomalyOutput(
                timestamp=item.timestamp,
                demand_kw=item.demand_kw,
                kind=item.kind,
                threshold_kw=item.threshold_kw,
            )
            for item in summary.anomalies
        ],
    )


@app.post("/demo/{scenario}", status_code=201)
def create_demo(
    scenario: str,
    repository: EnergyRepository = Depends(default_repository),
) -> dict[str, object]:
    if scenario not in {"normal", "after-hours-waste", "demand-spike"}:
        raise HTTPException(status_code=422, detail="Unsupported demo scenario.")
    identifier = datetime.now(timezone.utc).strftime("%H%M%S")
    building_id = f"DEMO-{scenario.upper()}-{identifier}"
    readings = simulate(
        building_id=building_id,
        intervals=96,
        scenario=scenario,
        start=datetime.now(timezone.utc).replace(
            hour=0, minute=0, second=0, microsecond=0
        ),
    )
    repository.add_many(readings)
    return {
        "building_id": building_id,
        "scenario": scenario,
        "readings_created": len(readings),
    }

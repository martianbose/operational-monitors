import os
import sqlite3
from contextlib import asynccontextmanager
from datetime import date, datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .analysis import STAGE_PROBABILITY, analyze
from .database import SalesRepository
from .demo import seed_demo
from .models import Opportunity


class OpportunityInput(BaseModel):
    company: str = Field(min_length=1, max_length=120)
    contact: str = Field(min_length=1, max_length=100)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=150)
    title: str = Field(min_length=3, max_length=180)
    stage: str = Field(pattern="^(lead|qualified|proposal|negotiation|won|lost)$")
    value: float = Field(ge=0)
    owner: str = Field(min_length=1, max_length=100)
    next_follow_up: date


class StageUpdate(BaseModel):
    stage: str = Field(pattern="^(lead|qualified|proposal|negotiation|won|lost)$")


def repository() -> SalesRepository:
    store = SalesRepository(Path(os.environ.get("SALES_PIPELINE_DB", "sales_pipeline.db")))
    store.initialize()
    return store


def payload(item: Opportunity) -> dict[str, object]:
    insight = analyze(item)
    return {
        "opportunity_id": item.opportunity_id, "company": item.company,
        "contact": item.contact, "email": item.email, "title": item.title,
        "stage": item.stage, "value": item.value, "probability": item.probability,
        "weighted_value": insight.weighted_value, "owner": item.owner,
        "next_follow_up": item.next_follow_up, "follow_up_status": insight.follow_up_status,
        "days_until_follow_up": insight.days_until_follow_up,
        "created_at": item.created_at, "updated_at": item.updated_at,
    }


@asynccontextmanager
async def lifespan(_: FastAPI):
    store = repository()
    seed_demo(store)
    yield


app = FastAPI(title="Sales Pipeline Monitor API", version="0.1.0", description="Track opportunities, forecasts, and follow-up performance.", lifespan=lifespan)
web = Path(__file__).with_name("web")
app.mount("/assets", StaticFiles(directory=web), name="assets")


@app.get("/", response_class=FileResponse)
def dashboard() -> FileResponse:
    return FileResponse(web / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/opportunities")
def opportunities(
    stage: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    store: SalesRepository = Depends(repository),
) -> dict[str, object]:
    items = store.list()
    if stage:
        items = [item for item in items if item.stage == stage]
    return {"opportunities": [payload(item) for item in items[:limit]]}


@app.get("/summary")
def summary(store: SalesRepository = Depends(repository)) -> dict[str, object]:
    items = store.list()
    active = [item for item in items if item.stage not in {"won", "lost"}]
    insights = [analyze(item) for item in active]
    closed = [item for item in items if item.stage in {"won", "lost"}]
    won = [item for item in closed if item.stage == "won"]
    return {
        "active_opportunities": len(active),
        "pipeline_value": round(sum(item.value for item in active), 2),
        "weighted_forecast": round(sum(item.weighted_value for item in insights), 2),
        "overdue_follow_ups": sum(item.follow_up_status == "overdue" for item in insights),
        "due_soon_follow_ups": sum(item.follow_up_status == "due-soon" for item in insights),
        "won_revenue": round(sum(item.value for item in won), 2),
        "win_rate": round(len(won) / len(closed) * 100, 1) if closed else 0,
    }


@app.post("/opportunities", status_code=201)
def create_opportunity(data: OpportunityInput, store: SalesRepository = Depends(repository)) -> dict[str, object]:
    now = datetime.now(timezone.utc)
    item = Opportunity(
        f"OPP-{uuid4().hex[:6].upper()}", data.company, data.contact, data.email,
        data.title, data.stage, data.value, STAGE_PROBABILITY[data.stage],
        data.owner, data.next_follow_up, now, now,
    )
    try:
        store.add(item)
    except sqlite3.IntegrityError as error:
        raise HTTPException(status_code=409, detail="Opportunity identifier conflict.") from error
    return payload(item)


@app.patch("/opportunities/{opportunity_id}/stage")
def update_stage(opportunity_id: str, data: StageUpdate, store: SalesRepository = Depends(repository)) -> dict[str, object]:
    try:
        item = store.update_stage(opportunity_id, data.stage, STAGE_PROBABILITY[data.stage], datetime.now(timezone.utc))
    except KeyError as error:
        raise HTTPException(status_code=404, detail="Opportunity not found.") from error
    return payload(item)


@app.get("/opportunities/export.csv")
def export(store: SalesRepository = Depends(repository)) -> Response:
    rows = ["opportunity_id,company,title,stage,value,probability,weighted_value,owner,next_follow_up,follow_up_status"]
    for item in store.list():
        row = payload(item)
        keys = ("opportunity_id", "company", "title", "stage", "value", "probability", "weighted_value", "owner", "next_follow_up", "follow_up_status")
        rows.append(",".join(f'"{row[key]}"' if "," in str(row[key]) else str(row[key]) for key in keys))
    return Response("\n".join(rows), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=sales-pipeline.csv"})

import os, sqlite3
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .analysis import dashboard_summary
from .database import AppointmentRepository
from .demo import seed_demo
from .models import Appointment


class AppointmentInput(BaseModel):
    customer: str = Field(min_length=1, max_length=100)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=150)
    provider_id: str
    service_id: str
    starts_at: datetime


def repository() -> AppointmentRepository:
    store = AppointmentRepository(Path(os.environ.get("APPOINTMENT_DB", "appointments.db")))
    store.initialize()
    return store


def payload(x: Appointment) -> dict[str, object]:
    return {"appointment_id": x.appointment_id, "customer": x.customer, "email": x.email, "provider_id": x.provider_id, "service_id": x.service_id, "starts_at": x.starts_at, "status": x.status}


@asynccontextmanager
async def lifespan(_: FastAPI):
    seed_demo(repository())
    yield


app = FastAPI(title="Appointment Operations Monitor API", version="0.1.0", description="Manage bookings, providers, services, utilization, and revenue.", lifespan=lifespan)
web = Path(__file__).with_name("web")
app.mount("/assets", StaticFiles(directory=web), name="assets")


@app.get("/", response_class=FileResponse)
def dashboard(): return FileResponse(web / "index.html")
@app.get("/health")
def health(): return {"status":"ok"}
@app.get("/appointments")
def appointments(store=Depends(repository)): return {"appointments":[payload(x) for x in store.appointments()]}
@app.get("/providers")
def providers(store=Depends(repository)): return {"providers":[{"provider_id":x.provider_id,"name":x.name,"specialty":x.specialty} for x in store.providers()]}
@app.get("/services")
def services(store=Depends(repository)): return {"services":[{"service_id":x.service_id,"name":x.name,"duration_minutes":x.duration_minutes,"price":x.price} for x in store.services()]}
@app.get("/summary")
def summary(store=Depends(repository)): return dashboard_summary(store.appointments(),store.providers(),store.services())
@app.post("/appointments",status_code=201)
def create_appointment(data:AppointmentInput,store=Depends(repository)):
    if data.provider_id not in {x.provider_id for x in store.providers()}: raise HTTPException(404,"Provider not found.")
    if data.service_id not in {x.service_id for x in store.services()}: raise HTTPException(404,"Service not found.")
    item=Appointment(f"APT-{uuid4().hex[:6].upper()}",data.customer,data.email,data.provider_id,data.service_id,data.starts_at,"booked",datetime.now(timezone.utc))
    try:store.add_appointment(item)
    except sqlite3.IntegrityError as error:raise HTTPException(409,"This provider already has an appointment at that time.") from error
    return payload(item)
@app.get("/appointments/export.csv")
def export(store=Depends(repository)):
    rows=["appointment_id,customer,email,provider_id,service_id,starts_at,status"]+[f"{x.appointment_id},{x.customer},{x.email},{x.provider_id},{x.service_id},{x.starts_at.isoformat()},{x.status}" for x in store.appointments()]
    return Response("\n".join(rows),media_type="text/csv")

import os
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import Depends,FastAPI
from fastapi.responses import FileResponse,Response
from fastapi.staticfiles import StaticFiles
from .analysis import analyze
from .database import WorkforceRepository
def repository():
    r=WorkforceRepository(Path(os.environ.get("WORKFORCE_DB","workforce.db")));r.initialize();return r
@asynccontextmanager
async def lifespan(_):
    r=repository();r.seed();yield
app=FastAPI(title="Workforce Operations Monitor API",version="0.1.0",description="Monitor employee schedules, attendance, overtime, and staffing coverage.",lifespan=lifespan)
web=Path(__file__).with_name("web");app.mount("/assets",StaticFiles(directory=web),name="assets")
@app.get("/",response_class=FileResponse)
def root():return FileResponse(web/"index.html")
@app.get("/health")
def health():return {"status":"ok"}
@app.get("/shifts")
def shifts(r=Depends(repository)):
    rows,_=analyze(r.rows());return {"shifts":rows}
@app.get("/summary")
def summary(r=Depends(repository)):
    rows,coverage=analyze(r.rows())
    return {"scheduled_shifts":len(rows),"present":sum(x["status"] in {"present","late"} for x in rows),"absent":sum(x["status"]=="absent" for x in rows),"late_arrivals":sum(x["late_minutes"]>0 for x in rows),"overtime_hours":round(sum(x["overtime_hours"] for x in rows),2),"staffing_gaps":sum(x["absent"]>0 for x in coverage),"coverage":coverage}
@app.get("/shifts/export.csv")
def export(r=Depends(repository)):
    rows,_=analyze(r.rows());header="shift_id,employee,department,date,start,end,status,worked_hours,overtime_hours,late_minutes";lines=[header]+[f'{x["id"]},{x["name"]},{x["department"]},{x["shift_date"]},{x["start_time"]},{x["end_time"]},{x["status"]},{x["worked_hours"]},{x["overtime_hours"]},{x["late_minutes"]}' for x in rows];return Response("\n".join(lines),media_type="text/csv")

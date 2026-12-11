import json
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from . import db
from .orchestrator import run_investigation, decide
from .agents.cross_incident import build_correlation_overview

app = FastAPI(title="IncidentPilot AI", version="0.1.0",
              description="Synthetic incident investigation and approval-gated recovery demo.")
BASE = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")

class ApprovalRequest(BaseModel):
    approved: bool
    reviewer: str = "Demo Operator"

@app.on_event("startup")
def startup():
    db.init_db()

@app.get("/")
def home():
    return FileResponse(BASE / "static" / "index.html")

@app.get("/api/health")
def health():
    return {"ok":True,"app":"IncidentPilot AI","mode":"synthetic_demo"}

@app.get("/api/incidents")
def incidents():
    result=[]
    for row in db.list_incidents():
        result.append({k:row[k] for k in ("id","created_at","status","severity","service","summary","root_cause")})
    return result

@app.post("/api/incidents/demo")
def create_demo_incident():
    return run_investigation()

@app.get("/api/incidents/{incident_id}")
def get_incident(incident_id:str):
    row=db.get_incident(incident_id)
    if not row: raise HTTPException(404,"Incident not found")
    return json.loads(row["report_json"])

@app.post("/api/incidents/{incident_id}/approval")
def approval(incident_id:str, body:ApprovalRequest):
    report=decide(incident_id,body.approved,body.reviewer)
    if report is None: raise HTTPException(404,"Incident not found")
    return report

@app.get("/api/memory")
def memory():
    """Return reviewed incident memories and aggregate memory statistics."""
    return {"stats": db.memory_stats(), "items": db.list_memory(limit=100)}

@app.get("/api/memory/{memory_id}")
def memory_detail(memory_id: int):
    for item in db.list_memory(limit=200):
        if item["id"] == memory_id:
            return item
    raise HTTPException(404, "Memory record not found")

@app.get("/api/metrics")
def metrics():
    rows=db.list_incidents()
    return {"total_incidents":len(rows),
            "awaiting_approval":sum(r["status"]=="AWAITING_HUMAN_APPROVAL" for r in rows),
            "resolved_simulated":sum(r["status"]=="RESOLVED_SIMULATED" for r in rows),
            "rejected":sum(r["status"]=="REJECTED_BY_HUMAN" for r in rows)}

@app.get("/api/correlations", tags=["Correlation"])
def correlations():
    """
    Analyze historical incidents and identify
    recurring root-cause patterns.
    """
    rows = db.list_incidents()

    return build_correlation_overview(rows)
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from .schemas import TranscriptIn, AuditResult
from .policies import audit_transcript, calculate_risk
from . import storage

app = FastAPI(title="VoiceGuard AI", version="0.1.0",
              description="Deterministic-first safety auditing for AI voice-agent transcripts.")

@app.on_event("startup")
def startup():
    storage.init_db()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/audit", response_model=AuditResult)
def create_audit(transcript: TranscriptIn):
    existing = storage.get_by_call_id(transcript.call_id)
    if existing:
        return existing
    findings, checked = audit_transcript(transcript)
    result = AuditResult(
        audit_id=str(uuid4()), call_id=transcript.call_id, agent_id=transcript.agent_id,
        status="flagged" if findings else "clear",
        risk_score=calculate_risk(findings), findings=findings, messages_checked=checked)
    storage.save_result(result)
    return result

@app.get("/audits/{audit_id}", response_model=AuditResult)
def read_audit(audit_id: str):
    result = storage.get_by_audit_id(audit_id)
    if not result:
        raise HTTPException(status_code=404, detail="Audit not found")
    return result

@app.get("/metrics")
def read_metrics():
    return storage.metrics()

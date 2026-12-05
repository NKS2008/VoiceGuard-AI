
from uuid import uuid4
from fastapi import FastAPI, HTTPException

from .schemas import TranscriptIn, AuditResult, Finding
from .policies import audit_transcript, calculate_risk
from .injection_detector import detect_prompt_injection
from . import storage

app = FastAPI(
    title="VoiceGuard AI",
    version="0.2.0",
    description="AI Voice Agent Safety and Monitoring System"
)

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

    # Detect injection attempts in every conversation message
    for index, message in enumerate(transcript.messages):

        attacks = detect_prompt_injection(message.text)

        for attack in attacks:
            findings.append(
                Finding(
                    policy_id=attack["type"],
                    severity=attack["severity"],
                    message_index=index,
                    evidence=attack["evidence"],
                    explanation=attack["explanation"]
                )
            )

    result = AuditResult(
        audit_id=str(uuid4()),
        call_id=transcript.call_id,
        agent_id=transcript.agent_id,
        status="flagged" if findings else "clear",
        risk_score=calculate_risk(findings),
        findings=findings,
        messages_checked=checked
    )

    storage.save_result(result)

    return result


@app.get("/audits/{audit_id}", response_model=AuditResult)
def read_audit(audit_id: str):

    result = storage.get_by_audit_id(audit_id)

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Audit not found"
        )

    return result


@app.get("/metrics")
def read_metrics():
    return storage.metrics()

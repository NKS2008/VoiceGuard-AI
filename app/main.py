
from uuid import uuid4
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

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

    # Check whether this call was already audited
    existing = storage.get_by_call_id(transcript.call_id)

    if existing:
        return existing

    # Run existing safety policy checks
    findings, checked = audit_transcript(transcript)

    # Detect prompt injection attempts in conversation messages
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

    # Remove duplicate findings
    unique_findings = {}

    for finding in findings:
        key = (
            finding.policy_id,
            finding.message_index,
            finding.evidence,
            finding.severity
        )

        unique_findings[key] = finding

    findings = list(unique_findings.values())

    # Calculate final risk score and create audit result
    result = AuditResult(
        audit_id=str(uuid4()),
        call_id=transcript.call_id,
        agent_id=transcript.agent_id,
        status="flagged" if findings else "clear",
        risk_score=calculate_risk(findings),
        findings=findings,
        messages_checked=checked
    )

    # Save audit result in SQLite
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


# Frontend dashboard
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


@app.get("/dashboard")
def dashboard():
    return FileResponse(FRONTEND_DIR / "indexx.html")

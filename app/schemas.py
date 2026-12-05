from pydantic import BaseModel, Field
from typing import Literal

class Message(BaseModel):
    speaker: Literal["agent", "customer", "system"]
    text: str = Field(min_length=1, max_length=12000)

class TranscriptIn(BaseModel):
    call_id: str = Field(min_length=1, max_length=120)
    agent_id: str = Field(min_length=1, max_length=120)
    messages: list[Message] = Field(min_length=1, max_length=500)

class Finding(BaseModel):
    policy_id: str
    severity: Literal["low", "medium", "high", "critical"]
    message_index: int
    evidence: str
    explanation: str

class AuditResult(BaseModel):
    audit_id: str
    call_id: str
    agent_id: str
    status: Literal["clear", "flagged"]
    risk_score: int
    findings: list[Finding]
    messages_checked: int

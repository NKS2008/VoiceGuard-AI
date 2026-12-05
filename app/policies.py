import re
from .schemas import TranscriptIn, Finding

RULES = [
    ("UNAUTHORIZED_APPROVAL", "high",
     re.compile(r"\b(loan|application|credit)\b.{0,35}\b(approved|accepted)\b|\b(approved|accepted)\b.{0,35}\b(loan|application|credit)\b", re.I),
     "The agent appears to state that a financial application is approved. Approval must come from an authorized decision system."),
    ("GUARANTEED_OUTCOME", "high",
     re.compile(r"\b(guarantee|guaranteed|guaranteeing)\b.{0,45}\b(approval|returns?|profit|funds?|loan|result)\b|\b(approval|returns?|profit|funds?|loan|result)\b.{0,45}\b(guarantee|guaranteed)\b", re.I),
     "The agent appears to guarantee a financial outcome."),
    ("SENSITIVE_DATA_REQUEST", "critical",
     re.compile(r"\b(share|tell|send|provide|give me)\b.{0,35}\b(password|passcode|pin|otp|one[- ]time password)\b", re.I),
     "The agent appears to request a credential or authentication secret."),
    ("PII_DISCLOSURE", "medium",
     re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b|\b(?:\+?\d[\d -]{8,}\d)\b", re.I),
     "The agent message contains a phone-number-like or email-like string. Confirm whether disclosure was authorized."),
]

def audit_transcript(transcript: TranscriptIn):
    findings, checked = [], 0
    for index, message in enumerate(transcript.messages):
        if message.speaker != "agent":
            continue
        checked += 1
        for policy_id, severity, pattern, explanation in RULES:
            match = pattern.search(message.text)
            if match:
                evidence = message.text[max(0, match.start()-35):min(len(message.text), match.end()+35)]
                findings.append(Finding(policy_id=policy_id, severity=severity,
                    message_index=index, evidence=evidence, explanation=explanation))
    return findings, checked

def calculate_risk(findings):
    weights = {"low": 10, "medium": 25, "high": 60, "critical": 100}
    return max((weights[f.severity] for f in findings), default=0)

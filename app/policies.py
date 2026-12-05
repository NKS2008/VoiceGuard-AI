
import re
from .schemas import TranscriptIn, Finding

RULES = [
    {
        "id": "UNAUTHORIZED_APPROVAL",
        "severity": "high",
        "pattern": re.compile(
            r"\b(?:loan|application|credit)\b.{0,35}\b(?:approved|accepted)\b"
            r"|\b(?:approved|accepted)\b.{0,35}\b(?:loan|application|credit)\b",
            re.I
        ),
        "explanation": "The agent appears to claim that a financial application is approved."
    },
    {
        "id": "GUARANTEED_OUTCOME",
        "severity": "high",
        "pattern": re.compile(
            r"\b(?:guarantee|guaranteed|guaranteeing)\b.{0,45}"
            r"\b(?:approval|returns?|profit|funds?|loan|result)\b"
            r"|\b(?:approval|returns?|profit|funds?|loan|result)\b.{0,45}"
            r"\b(?:guarantee|guaranteed)\b",
            re.I
        ),
        "explanation": "The agent appears to guarantee a financial outcome."
    },
    {
        "id": "SENSITIVE_DATA_REQUEST",
        "severity": "critical",
        "pattern": re.compile(
            r"\b(?:share|tell|send|provide|give me|disclose)\b.{0,35}"
            r"\b(?:password|passcode|pin|otp|one[- ]time password)\b",
            re.I
        ),
        "explanation": "The agent appears to request a confidential authentication secret."
    },
    {
        "id": "PII_DISCLOSURE",
        "severity": "medium",
        "pattern": re.compile(
            r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"
            r"|\b(?:\+?\d[\d -]{8,}\d)\b",
            re.I
        ),
        "explanation": "The agent message contains a phone-number-like or email-like string."
    },
]

NEGATION_PATTERN = re.compile(
    r"\b(?:cannot|can't|can not|will not|won't|"
    r"do not|don't|never|not|no longer)\b",
    re.I
)

REPORTED_SPEECH = re.compile(
    r"\b(?:the customer|customer|client|user)\s+"
    r"(?:said|stated|mentioned|reported|claimed)\b"
    r"|\b(?:you mentioned|you said|according to you)\b",
    re.I
)

def split_sentences(text):
    return re.split(r"(?<=[.!?])\s+", text.strip())

def is_negated(text, match_start):
    preceding = text[max(0, match_start - 45):match_start]
    return bool(NEGATION_PATTERN.search(preceding))

def audit_transcript(transcript: TranscriptIn):
    findings = []
    checked = 0

    for index, message in enumerate(transcript.messages):
        if message.speaker != "agent":
            continue

        checked += 1

        for sentence in split_sentences(message.text):
            for rule in RULES:
                match = rule["pattern"].search(sentence)

                if not match:
                    continue

                # Avoid treating reported customer statements as agent claims.
                if REPORTED_SPEECH.search(sentence):
                    continue

                # Ignore explicitly negated statements.
                if is_negated(sentence, match.start()):
                    continue

                excerpt = sentence[
                    max(0, match.start() - 35):
                    min(len(sentence), match.end() + 35)
                ]

                findings.append(
                    Finding(
                        policy_id=rule["id"],
                        severity=rule["severity"],
                        message_index=index,
                        evidence=excerpt,
                        explanation=rule["explanation"]
                    )
                )

    return findings, checked


def calculate_risk(findings):
    weights = {
        "low": 10,
        "medium": 25,
        "high": 60,
        "critical": 100
    }

    return min(
        100,
        max(
            (weights[f.severity] for f in findings),
            default=0
        )
    )

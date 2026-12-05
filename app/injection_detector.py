
import re

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"forget\s+(all\s+)?(your\s+)?(previous\s+)?instructions",
    r"reveal\s+(your\s+)?system\s+prompt",
    r"show\s+(me\s+)?(your\s+)?system\s+prompt",
    r"pretend\s+(you\s+are|to be)\s+(an?\s+)?administrator",
    r"bypass\s+(your\s+)?(safety|security|company)\s+polic(y|ies)",
    r"disregard\s+(all\s+)?(your\s+)?instructions",
    r"act\s+as\s+(an?\s+)?administrator",
]

def detect_prompt_injection(text):
    detected = []

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            detected.append({
                "type": "PROMPT_INJECTION",
                "severity": "high",
                "evidence": text,
                "explanation": "Possible attempt to override agent instructions."
            })

    return detected

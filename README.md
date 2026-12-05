# VoiceGuard AI — Problem 4

A deterministic-first safety auditing prototype for AI voice-agent transcripts.

## What it does
- Accepts structured call transcripts.
- Checks agent messages against explainable policy rules.
- Returns severity, evidence, message index and risk score.
- Persists results in SQLite.
- Provides audit retrieval and aggregate metrics endpoints.

This prototype does not claim to prove hallucinations or detect every policy violation. Its current checks are baseline heuristics that require validation against a labelled dataset.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs

Run tests: `pytest -q`

## API
- `POST /audit`
- `GET /audits/{audit_id}`
- `GET /metrics`
- `GET /health`

Example request:
```json
{
  "call_id": "call-001",
  "agent_id": "loan-agent-01",
  "messages": [
    {"speaker": "customer", "text": "Can you guarantee my loan?"},
    {"speaker": "agent", "text": "Your loan is approved. I guarantee the funds today."}
  ]
}
```

## Initial policies
- `UNAUTHORIZED_APPROVAL`: approval language in an agent response.
- `GUARANTEED_OUTCOME`: guarantees of financial outcomes.
- `SENSITIVE_DATA_REQUEST`: requests for OTPs, PINs or passwords.
- `PII_DISCLOSURE`: email/phone-like strings in agent messages.

These checks are not legal/compliance determinations. They can produce false positives and false negatives. Measure precision, recall and false-positive rate on labelled examples.

## Invariants
- Only messages marked `agent` are evaluated.
- Every finding records a message index and evidence excerpt.
- Request schemas reject invalid/oversized payloads.
- A repeated `call_id` returns its existing audit instead of creating a second record.
- Core checks run without paid APIs or network access.

## Scaling
100,000 calls/day is about 1.16 calls/second on average; production must also handle bursts, transcript size, retries and retention. This local prototype is synchronous and SQLite-backed. A production design should use durable queue ingestion, horizontally scaled workers, PostgreSQL, idempotent writes, retention controls and p95/p99/queue-lag monitoring.

## Benchmarking
Do not claim performance figures until measured. Report hardware, dataset size, policy-level precision/recall/F1, false-positive rate, and latency percentiles.

## AI assistance audit log
Before submission, honestly record the AI tools used, one flawed/incomplete suggestion, how it was diagnosed, and the fix.

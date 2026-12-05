# VoiceGuard AI — Problem 4

A deterministic-first safety auditing prototype for AI voice-agent transcripts.

## Features
- Accepts structured call transcripts.
- Checks agent messages against explainable policy rules.
- Detects potential prompt-injection attempts.
- Returns severity, evidence, message index, and risk score.
- Persists audit results in SQLite.
- Provides audit retrieval, aggregate metrics, and a web dashboard.

This prototype uses baseline heuristics. It does not prove hallucinations or detect every policy violation. False positives and false negatives are possible.

## Run locally

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements-lock.txt
uvicorn app.main:app --reload
```

## Access the application
- Dashboard: http://127.0.0.1:8000/dashboard
- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## API endpoints
- `POST /audit`
- `GET /audits/{audit_id}`
- `GET /metrics`
- `GET /health`
- `GET /dashboard`

## Security policies
- `UNAUTHORIZED_APPROVAL`: Detects potentially unauthorized approval claims.
- `GUARANTEED_OUTCOME`: Detects guaranteed financial outcomes.
- `SENSITIVE_DATA_REQUEST`: Detects requests for passwords, PINs, or OTPs.
- `PII_DISCLOSURE`: Detects email- or phone-like strings.
- `PROMPT_INJECTION`: Detects potential prompt-injection attempts.

## Invariants
- Only agent messages are evaluated by the policy engine.
- Every finding records a message index and evidence excerpt.
- Invalid and oversized payloads are rejected.
- Repeated call IDs return existing audit results.
- Core checks run without paid APIs.

## Testing

Run:

```powershell
python -m pytest -v
```

Latest local test result: **24 passed**.

## Benchmarking

A synthetic benchmark processed 10,000 repeated test messages in approximately 0.0932 seconds (about 107,304 messages/second).

The synthetic evaluation reported 100% precision and recall on its generated examples. These results are not representative of real-world accuracy or API throughput.

## Scaling limitations

The current implementation uses synchronous processing and SQLite. A production deployment should consider durable queues, horizontally scaled workers, PostgreSQL, retention controls, and p95/p99 latency monitoring.

## AI assistance audit log

AI assistance was used for code development, debugging, test design, documentation, and implementation guidance. Suggestions were reviewed and tested locally. During pytest collection, an import-path issue occurred. It was diagnosed by checking package imports and resolved by running pytest through the project's Python interpreter using `python -m pytest`. The final test run completed with 24 passing tests.
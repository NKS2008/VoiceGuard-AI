# \# VoiceGuard AI — Yubi Engineering Campus Challenge

# 

# \## 1. Problem Definition

# Autonomous voice agents can produce unsafe or policy-violating responses. Reviewing large volumes of call transcripts manually is slow and difficult to scale. VoiceGuard AI provides automated transcript auditing to identify suspicious agent behaviour and prompt-injection attempts.

# 

# \## 2. Solution Approach and Use Case

# VoiceGuard AI accepts structured call transcripts through a REST API. It checks agent messages against policy rules and scans conversation messages for known prompt-injection patterns. It returns structured findings, severity levels, evidence, explanations and a risk score.

# 

# Example use case: auditing customer-support voice-agent conversations for unauthorised approvals, guaranteed outcomes, sensitive credential requests and instruction-override attempts.

# 

# \## 3. UI Design

# The prototype provides an interactive web dashboard for submitting transcripts, viewing audit results, monitoring API health and reviewing aggregate metrics. FastAPI Swagger UI at `/docs` also allows users to submit API requests and inspect responses.

# 

# \## 4. Architecture and Technical Approach

# \- API layer: FastAPI

# \- Input validation: Pydantic

# \- Policy engine: Python rule-based detection

# \- Injection detector: Regex-based pattern matching

# \- Storage: SQLite-backed audit storage

# \- Frontend: HTML, CSS and JavaScript

# \- Testing: Pytest

# \- Benchmarking: Python performance scripts

# 

# The API validates transcripts, runs detection, calculates a risk score and stores the audit result.

# 

# \## 5. Invariants, Concurrency and Edge Cases

# \- Only supported speaker roles are accepted.

# \- Empty transcripts and invalid inputs are rejected.

# \- Agent policy checks are separated from customer messages.

# \- Duplicate call IDs return the existing audit result.

# \- Tests cover policy detection, negation, reported speech, prompt injection, invalid inputs and concurrent duplicate requests.

# 

# Concurrency guarantees depend on the storage implementation and should be validated under production database conditions.

# 

# \## 6. Empirical Benchmarks

# A local synthetic benchmark processed 10,000 messages in 0.0932 seconds, approximately 107,304 messages per second.

# 

# The test set contained 5,000 repeated attack examples and 5,000 repeated normal examples.

# 

# \- True positives: 5,000

# \- False positives: 0

# \- True negatives: 5,000

# \- False negatives: 0

# \- Precision: 100%

# \- Recall: 100%

# 

# These results apply only to this repeated synthetic dataset. They do not establish real-world detection accuracy or full API throughput.

# 

# \## 7. Trade-offs and Scaling Limits

# The prototype uses lightweight regex rules, which are fast and inexpensive but may miss paraphrased attacks and produce false positives in unfamiliar contexts. The benchmark measures detector throughput, not end-to-end capacity for 100,000 daily calls.

# 

# Production scaling would require a larger labelled evaluation dataset, stronger semantic detection, database concurrency testing, monitoring, queue-based processing and load testing.

# 

# \## 8. AI Assistance Audit Log

# ChatGPT was used for implementation guidance, debugging, test-case suggestions, benchmark-script creation and documentation drafting.

# 

# One incomplete AI suggestion used `requirements.txt` and `.venv` in the README setup instructions, whereas the project uses `requirements-lock.txt` and `venv`. This mismatch was identified by checking the actual project files and corrected in the documentation.

# 

# The developer executed commands, integrated the code, reviewed suggestions and validated the implementation through local testing. The final test suite completed with 24 passing tests.


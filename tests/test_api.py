from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    assert client.get("/health").json() == {"status": "ok"}

def test_audit_endpoint():
    payload = {"call_id": "api-test-unique-001", "agent_id": "agent-test",
        "messages": [{"speaker": "agent", "text": "Please share your OTP with me."}]}
    response = client.post("/audit", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "flagged"
    assert body["risk_score"] == 100
    assert body["findings"][0]["message_index"] == 0

def test_empty_messages_rejected():
    response = client.post("/audit", json={
        "call_id": "empty-test",
        "agent_id": "agent-01",
        "messages": []
    })
    assert response.status_code == 422


def test_invalid_speaker_rejected():
    response = client.post("/audit", json={
        "call_id": "invalid-speaker",
        "agent_id": "agent-01",
        "messages": [
            {"speaker": "hacker", "text": "Hello"}
        ]
    })
    assert response.status_code == 422


def test_missing_call_id_rejected():
    response = client.post("/audit", json={
        "agent_id": "agent-01",
        "messages": [
            {"speaker": "customer", "text": "Hello"}
        ]
    })
    assert response.status_code == 422


def test_duplicate_call_returns_same_audit():
    payload = {
        "call_id": "duplicate-test-001",
        "agent_id": "agent-01",
        "messages": [
            {
                "speaker": "agent",
                "text": "Hello, how can I help you?"
            }
        ]
    }

    first = client.post("/audit", json=payload)
    second = client.post("/audit", json=payload)

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["audit_id"] == second.json()["audit_id"]


from concurrent.futures import ThreadPoolExecutor

def test_concurrent_duplicate_requests():
    payload = {
        "call_id": "concurrent-test-001",
        "agent_id": "agent-01",
        "messages": [
            {
                "speaker": "agent",
                "text": "Hello, how can I help you?"
            }
        ]
    }

    def send_request():
        return client.post("/audit", json=payload)

    with ThreadPoolExecutor(max_workers=5) as executor:
        responses = list(executor.map(
            lambda _: send_request(), range(5)
        ))

    assert all(r.status_code == 200 for r in responses)

    audit_ids = [r.json()["audit_id"] for r in responses]
    assert len(set(audit_ids)) == 1


from concurrent.futures import ThreadPoolExecutor

def test_concurrent_duplicate_requests():
    payload = {
        "call_id": "concurrent-test-001",
        "agent_id": "agent-01",
        "messages": [
            {
                "speaker": "agent",
                "text": "Hello, how can I help you?"
            }
        ]
    }

    def send_request():
        return client.post("/audit", json=payload)

    with ThreadPoolExecutor(max_workers=5) as executor:
        responses = list(executor.map(
            lambda _: send_request(), range(5)
        ))

    assert all(r.status_code == 200 for r in responses)

    audit_ids = [r.json()["audit_id"] for r in responses]
    assert len(set(audit_ids)) == 1


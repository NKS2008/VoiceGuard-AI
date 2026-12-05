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

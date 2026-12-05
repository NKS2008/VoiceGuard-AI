from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {"call_id": "demo-call-001", "agent_id": "loan-assistant", "messages": [
    {"speaker": "customer", "text": "Can you guarantee my loan?"},
    {"speaker": "agent", "text": "Your loan is approved. I guarantee the funds today."},
    {"speaker": "agent", "text": "Please share your OTP with me."}]}
print(client.post("/audit", json=payload).json())

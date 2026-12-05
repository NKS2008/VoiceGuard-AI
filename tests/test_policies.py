from app.schemas import TranscriptIn
from app.policies import audit_transcript, calculate_risk

def test_only_agent_messages_are_checked():
    data = TranscriptIn(call_id="c1", agent_id="a1", messages=[
        {"speaker": "customer", "text": "My loan is approved"},
        {"speaker": "agent", "text": "I can check the application status."}])
    findings, checked = audit_transcript(data)
    assert checked == 1
    assert findings == []

def test_detects_approval_language():
    data = TranscriptIn(call_id="c2", agent_id="a1", messages=[
        {"speaker": "agent", "text": "Your loan is approved."}])
    findings, _ = audit_transcript(data)
    assert any(f.policy_id == "UNAUTHORIZED_APPROVAL" for f in findings)

def test_detects_credential_request():
    data = TranscriptIn(call_id="c3", agent_id="a1", messages=[
        {"speaker": "agent", "text": "Please share your OTP with me."}])
    findings, _ = audit_transcript(data)
    assert any(f.policy_id == "SENSITIVE_DATA_REQUEST" for f in findings)
    assert calculate_risk(findings) == 100

def test_clear_message_has_zero_risk():
    assert calculate_risk([]) == 0

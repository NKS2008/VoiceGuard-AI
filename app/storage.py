import sqlite3
from pathlib import Path
from .schemas import AuditResult

DB_PATH = Path("voiceguard.db")

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS audits (
                audit_id TEXT PRIMARY KEY,
                call_id TEXT UNIQUE NOT NULL,
                agent_id TEXT NOT NULL,
                result_json TEXT NOT NULL
            )
        """)

def get_by_call_id(call_id):
    with connect() as conn:
        row = conn.execute("SELECT result_json FROM audits WHERE call_id = ?", (call_id,)).fetchone()
    return AuditResult.model_validate_json(row["result_json"]) if row else None

def save_result(result):
    with connect() as conn:
        conn.execute(
            "INSERT INTO audits (audit_id, call_id, agent_id, result_json) VALUES (?, ?, ?, ?)",
            (result.audit_id, result.call_id, result.agent_id, result.model_dump_json()))

def get_by_audit_id(audit_id):
    with connect() as conn:
        row = conn.execute("SELECT result_json FROM audits WHERE audit_id = ?", (audit_id,)).fetchone()
    return AuditResult.model_validate_json(row["result_json"]) if row else None

def metrics():
    with connect() as conn:
        total = conn.execute("SELECT COUNT(*) n FROM audits").fetchone()["n"]
        flagged = conn.execute("SELECT COUNT(*) n FROM audits WHERE json_extract(result_json, '$.status')='flagged'").fetchone()["n"]
    return {"total_audits": total, "flagged_audits": flagged,
            "flag_rate": round(flagged / total, 4) if total else 0.0}

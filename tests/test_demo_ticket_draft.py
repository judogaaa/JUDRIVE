"""Demo agent must produce a persisted ticket draft for B418/S-0009 when RAG grounds F01."""

from __future__ import annotations

import importlib
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))


@pytest.fixture()
def demo_client(monkeypatch, tmp_path):
    db = tmp_path / "demo-draft.sqlite"
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("GIGACHAT_CREDENTIALS", "")
    monkeypatch.setenv("DEMO_WITHOUT_GROQ", "true")
    monkeypatch.setenv("FLEET_DATA_PATH", str(ROOT / "data" / "portfolio" / "vehicles.json"))
    monkeypatch.setenv("PDF_DIR", str(ROOT / "materials" / "portfolio_manuals"))
    monkeypatch.setenv("DB_PATH", str(db))
    monkeypatch.setenv("MOCK_ML_URL", os.getenv("MOCK_ML_URL", "http://127.0.0.1:8001"))
    monkeypatch.setenv("MOCK_TOIR_URL", os.getenv("MOCK_TOIR_URL", "http://127.0.0.1:8002"))

    from app.auth.chief_session import hash_password

    monkeypatch.setenv("CHIEF_USERNAME", "demo")
    monkeypatch.setenv(
        "CHIEF_PASSWORD_HASH",
        hash_password("portfolio-demo12", "portfoliodemo12"),
    )
    monkeypatch.setenv("SESSION_SECRET", "test-session-secret-32chars-long")

    import app.main as main

    importlib.reload(main)
    main.get_settings.cache_clear()
    main._refresh_settings()
    return TestClient(main.app), db


def test_demo_prepare_ticket_creates_draft(demo_client):
    client, _db = demo_client
    login = client.post("/api/auth/login", json={"username": "demo", "password": "portfolio-demo12"})
    assert login.status_code == 200, login.text

    conv = client.post("/api/conversations", json={"vehicle_id": "B418HK98", "session_id": "S-0009"})
    assert conv.status_code == 200
    cid = conv.json()["conversation_id"]
    reply = client.post(
        f"/api/conversations/{cid}/messages",
        json={"message": "Подготовь заявку", "locale": "ru", "action": "prepare_ticket"},
    )
    assert reply.status_code == 200
    body = reply.json()
    draft = body.get("draft")
    assert draft and draft.get("draft_id"), body
    trace = body.get("tool_trace") or []
    prep = next((t for t in trace if t.get("tool") == "prepare_defect_ticket"), None)
    assert prep, trace
    assert prep.get("result", {}).get("status") == "draft_ready"
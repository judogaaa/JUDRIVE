import importlib
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("GIGACHAT_CREDENTIALS", "")
    monkeypatch.setenv("DEMO_WITHOUT_GROQ", "true")
    monkeypatch.setenv("FLEET_DATA_PATH", str(ROOT / "data" / "portfolio" / "vehicles.json"))
    monkeypatch.setenv("PDF_DIR", str(ROOT / "materials" / "portfolio_manuals"))
    monkeypatch.setenv("DB_PATH", str(ROOT / "local-data" / "test-demo.sqlite"))
    monkeypatch.setenv("MOCK_ML_URL", os.getenv("MOCK_ML_URL", "http://127.0.0.1:8001"))
    monkeypatch.setenv("MOCK_TOIR_URL", os.getenv("MOCK_TOIR_URL", "http://127.0.0.1:8002"))

    from app.config import get_settings

    get_settings.cache_clear()
    import app.main as main

    importlib.reload(main)
    get_settings.cache_clear()
    return TestClient(main.app)


def test_health_reports_demo_agent(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["gigachat_agent"] == "demo"


@pytest.mark.integration
def test_demo_chat_turn_without_groq(client):
    try:
        import httpx

        if httpx.get("http://127.0.0.1:8001/health", timeout=2).status_code != 200:
            pytest.skip("Mock ML не запущен")
    except Exception:
        pytest.skip("Mock ML не запущен")

    conv = client.post("/api/conversations", json={"vehicle_id": "M333YK47", "session_id": "S-0006"})
    assert conv.status_code == 200
    cid = conv.json()["conversation_id"]
    reply = client.post(
        f"/api/conversations/{cid}/messages",
        json={"message": "Объясни результат диагностики", "locale": "ru"},
    )
    assert reply.status_code == 200
    body = reply.json()
    assert body.get("reply")
    assert body.get("tool_trace")
"""Общие настройки pytest (отключение demo fallback для Groq-моков)."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))


@pytest.fixture(autouse=True)
def _disable_demo_fallback_unless_demo_module(request, monkeypatch):
    if request.module.__name__.endswith("test_demo_mode"):
        return
    monkeypatch.setenv("DEMO_MODE", "false")
    monkeypatch.setenv("DEMO_WITHOUT_GROQ", "false")
    if not os.getenv("GROQ_API_KEY"):
        monkeypatch.setenv("GROQ_API_KEY", "unit-test-key")
    from app.main import _refresh_settings

    _refresh_settings()


@pytest.fixture()
def agent():
    from app.main import agent as orchestrator

    return orchestrator
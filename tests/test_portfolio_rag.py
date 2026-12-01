import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.rag.service import ManualRagService  # noqa: E402


@pytest.fixture(scope="module")
def service() -> ManualRagService:
    db = ROOT / "local-data" / "test-portfolio-rag.sqlite"
    pdf = ROOT / "materials" / "portfolio_manuals"
    if not pdf.is_dir():
        pytest.skip("run scripts/generate_portfolio_manuals.py first")
    return ManualRagService(db, pdf)


def test_portfolio_manual_search(service: ManualRagService):
    if service.status().get("missing_files"):
        pytest.skip("portfolio manuals missing")
    service.ensure_index()
    result = service.search("ЯМЗ-236М2", "тепловые зазоры клапанного механизма", limit=5)
    assert result["status"] == "ok"
    assert result["results"]
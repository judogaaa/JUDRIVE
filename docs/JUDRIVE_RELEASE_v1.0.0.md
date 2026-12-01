# JUDRIVE Public Portfolio Edition — Release v1.0.0

**Date:** 2026-12-01

## Repository

| Field | Value |
|-------|--------|
| URL | https://github.com/judogaaa/JUDRIVE |
| Public | **Yes** |
| Archived | **No** |
| Default branch | **main** |
| Remote branches | **main** only |
| GitHub Release | https://github.com/judogaaa/JUDRIVE/releases/tag/v1.0.0 |

## Commits (reference)

| Role | SHA |
|------|-----|
| Portfolio implementation (first feature) | `5f5d8ed` |
| Functional hardening (demo ticket + E2E) | `d432025` |
| Release documentation + tag `v1.0.0` | commit, на который указывает тег `v1.0.0` (см. Releases) |

## Pre-release verification (2026-12-01)

| Check | Result |
|-------|--------|
| Gitleaks `main` | **81 commits scanned**, **no leaks found** |
| `pytest -m "not integration"` | **259 passed**, 1 skipped, 3 deselected |
| `npm run build` | **OK** |
| `docker compose -f compose.portfolio.yaml config` | **OK** |
| `git grep` VPS/domain on `main` history | **No matches** |
| Local `.env` | **Not read** (gitignored) |

## Last confirmed Docker E2E (2026-12-01, commit `d432025`)

`python scripts/e2e_portfolio_compose.py --restart-persistence` → **OVERALL PASS**

- Services healthy, frontend **200**, health `gigachat_agent: demo`
- Fleet **50**, diagnose normal + B418/S-0009 **F01**
- RAG hit, demo chat, **`draft_id`** via API, survives backend restart (volume)

Повторный E2E на этом релизном шаге **не запускался** (только документация и тег).

## Demo Mode — ограничения

- Текстовый агент и черновики заявок — **без** `GIGACHAT_CREDENTIALS`.
- **STT / голос** — требует `GIGACHAT_CREDENTIALS` (иначе 401 без входа, 503 после входа).
- Demo chief `demo` / `portfolio-demo12` и `SESSION_SECRET` в compose — **только для локального стенда**; смените перед публичным хостингом.
- Подтверждение заявки в Mock ТОиР в автоматическом E2E **не вызывается** (намеренно).

## Release notes (summary)

**JUDRIVE Public Portfolio Edition v1.0.0**

- Full-stack fleet management platform.
- FastAPI backend and React frontend.
- AI-powered diagnostics.
- Retrieval-Augmented Generation.
- Tool-based AI Agent.
- Deterministic Demo Mode.
- Synthetic fleet and technical manuals.
- Ticket draft generation with evidence validation.
- Docker Compose deployment.
- Automated tests and security scanning.

## Known remaining (non-blocking)

1. Ticket confirm → Mock ТОиР — только ручное подтверждение механиком.
2. Ротация старых секретов с бывшего VPS (вне репозитория).
3. Production HTTPS/Caddy стенд — вне scope Portfolio Edition compose.
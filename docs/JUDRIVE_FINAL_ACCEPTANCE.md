# JUDRIVE — Final Publication and Acceptance

**Date:** 2026-12-01 (UTC+3)  
**Repository:** https://github.com/judogaaa/JUDRIVE

## Publication status

| Check | Result |
|-------|--------|
| GitHub unarchived | **Yes** (`isArchived: false`) |
| Public | **Yes** (`isPrivate: false`) |
| Default branch | **main** |
| Portfolio implementation SHA | **`6b85fbc143cab5572668bef1f92e97d16f97d70d`** (last portfolio feature commit before doc-only follow-ups) |
| Previous remote `main` | `8f4bd4d0e372a8d417bd4efe23d7cace9f1442dd` (replaced via `--force-with-lease`) |
| Remote branches | **Only `main`** (11 stale branches deleted) |
| Remote tags | **None** (404 — no tags namespace) |

### Local `main` history (portfolio)

| SHA | Summary |
|-----|---------|
| `6b85fbc` | docs: TASKS after portfolio execution |
| `5b32d65` | fix: VPS script removed, GigaChat+demo health, tests |
| `0a5fa2d` | merge: origin/main GigaChat + portfolio demo |
| `5f5d8ed` | feat: public portfolio edition |

## Security and history

| Check | Result |
|-------|--------|
| `git grep` on `git rev-list main` for `158.255` / `judrive.judoga` | **No matches** |
| Gitleaks `main` (local) | **76 commits, no leaks** |
| Gitleaks `origin/main` (post-push) | **76 commits, no leaks** |
| `scripts/Invoke-JudriveLive.ps1` | **Absent** (removed + filtered from history) |
| Local `.env` | **Not modified** (gitignored) |

**Note:** Pre-push remote branches (`codex/live-vps-acceptance`, `origin/main` @ `8f4bd4d`, etc.) **did** contain `judrive.judoga.ru` and `158.255.0.101`; they were **not** carried into published `main` and **were deleted** from GitHub.

### Stale branches — merge decision

- Local `main` already includes **merged `origin/main` @ `8f4bd4d`** (GigaChat, jury baseline) plus **Portfolio Edition** (demo agent, synthetic fleet/PDF, `compose.portfolio.yaml`).
- `origin/fix/submission-hardening` had no commits ahead of old `origin/main` on the shared line; diff vs local `main` is dominated by portfolio additions (not regressions).
- No additional cherry-picks were applied to avoid disturbing verified portfolio behaviour.

## Automated tests (2026-12-01)

| Suite | Result |
|-------|--------|
| `pytest -m "not integration"` | **238 passed**, 1 skipped, 3 deselected |
| `npm run build` (frontend) | **OK** (prior acceptance run) |

## Docker E2E (2026-12-01, after Docker Desktop start)

| Step | Result |
|------|--------|
| Docker daemon | **OK** (`docker ps` after `D:\DockerDesktop\Docker Desktop.exe`) |
| `compose.portfolio.yaml up --build -d` | **OK** (after fixes: `.dockerignore` portfolio PDFs, UI build `context: .`, `toir` `MOCK_DATA_PATH`, demo `action` handling) |
| Frontend `GET http://127.0.0.1:8080` | **200** (HTML) |
| Backend `GET /api/health` | **200** — `gigachat_agent: "demo"`, `status: "ok"` |
| Demo auth `demo` / `portfolio-demo12` | **200** |
| Fleet `GET /api/vehicles` | **200**, **50** vehicles |
| Diagnose `M333YK47` / `S-0006` | **200**, `status: normal` |
| RAG `POST /api/manuals/search` | **200**, **1** hit |
| Demo chat `POST .../messages` | **200**, **2** tool steps, reply prefix `Демо-режим: отклонение ML…` |
| Ticket draft (`prepare_ticket` on anomaly) | **200**, `draft_id: null` (demo agent did not persist a draft in this run) |
| SQLite volume | **File present** `judrive-portfolio.sqlite` (~140 KiB) under `/app/local-data/` before shutdown |
| Log secret pattern scan | **0** hits for `gsk_`, `GIGACHAT_CREDENTIALS`, `GROQ_API`, `portfolio-demo12`; **0** tracebacks in log snapshot |
| `docker compose down` | **OK** (containers/network removed; volume retained) |

Automated script: `python scripts/e2e_portfolio_compose.py` → **OVERALL PASS** (except draft_id nuance above).

## Product acceptance checklist

| Requirement | Status |
|-------------|--------|
| Portfolio Edition on public `main` | **Confirmed** |
| Demo Mode without cloud API keys | **Verified in Docker** (`demo_agent`, compose env) |
| GigaChat optional via env | **Confirmed** (`.env.example`) |
| No VPS/IP/domain in published history | **Confirmed** on `main` |
| No secrets in public refs (gitleaks) | **Confirmed** |
| Other repos / infrastructure | **Not touched** |

## Backup (pre-publication)

`C:\Users\Egor\AppData\Local\Cursor\AgentStores\cursor_agent_stores\u514857940\files\JUDRIVE-backup-20261201-160201\` (`judrive-full.bundle`, `uncommitted.patch`).

## Outstanding (non-blocking)

1. **Ticket draft in demo compose** — automated `prepare_ticket` returned `draft_id: null`; manual UI confirm flow not exercised in this script.
2. Rotate any credentials that ever lived on the decommissioned VPS (operator action, outside repo).
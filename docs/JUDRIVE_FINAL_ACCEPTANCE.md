# JUDRIVE — Final Publication and Acceptance

**Date:** 2026-12-01 (UTC+3)  
**Repository:** https://github.com/judogaaa/JUDRIVE

## Publication status

| Check | Result |
|-------|--------|
| GitHub unarchived | **Yes** (`isArchived: false`) |
| Public | **Yes** (`isPrivate: false`) |
| Default branch | **main** |
| Текущий `main` (на момент последней приёмки) | См. [релиз v1.0.0](JUDRIVE_RELEASE_v1.0.0.md) |
| Portfolio implementation (первый feature-коммит) | **`5f5d8ed`** — `feat: public portfolio edition` |
| Previous remote `main` | `8f4bd4d0e372a8d417bd4efe23d7cace9f1442dd` (replaced via `--force-with-lease`) |
| Remote branches | **Only `main`** (11 stale branches deleted) |
| Remote tags | **`v1.0.0`** (annotated) → `8f6cbb44ef2b6865c461ebe3c6078900ab848efc` |
| GitHub Release | https://github.com/judogaaa/JUDRIVE/releases/tag/v1.0.0 |

### Цепочка коммитов Portfolio Edition (актуальная `main`)

| SHA | Назначение |
|-----|------------|
| `5f5d8ed` | Первоначальное добавление Public Portfolio Edition (demo agent, synthetic data, compose, CI) |
| `0a5fa2d` | Слияние с `origin/main`: GigaChat + portfolio demo |
| `5b32d65` | Технические исправления: удаление VPS-скрипта, health/tests |
| `6b85fbc` | Документация: обновление `TASKS.md` (не код продукта) |
| `69d365c` | Compose E2E fixes (dockerignore, UI build context, toir data) |
| `d432025` | Demo ticket draft (B418/S-0009 F01), усиленный E2E |

## Security and history

| Check | Result |
|-------|--------|
| `git grep` on `git rev-list main` for `158.255` / `judrive.judoga` | **No matches** |
| Gitleaks `main` (2026-12-01, pre-release) | **81 commits scanned, no leaks found** |
| `scripts/Invoke-JudriveLive.ps1` | **Absent** (removed + filtered from history) |
| Local `.env` | **Not modified** (gitignored) |

**Note:** Pre-push remote branches (`codex/live-vps-acceptance`, `origin/main` @ `8f4bd4d`, etc.) **did** contain `judrive.judoga.ru` and `158.255.0.101`; they were **not** carried into published `main` and **were deleted** from GitHub.

### Stale branches — merge decision

- Local `main` already includes **merged `origin/main` @ `8f4bd4d`** (GigaChat, jury baseline) plus **Portfolio Edition** (demo agent, synthetic fleet/PDF, `compose.portfolio.yaml`).
- `origin/fix/submission-hardening` had no commits ahead of old `origin/main` on the shared line; diff vs local `main` is dominated by portfolio additions (not regressions).
- No additional cherry-picks were applied to avoid disturbing verified portfolio behaviour.

## Automated tests and release gate (2026-12-01)

| Suite | Result |
|-------|--------|
| `pytest -m "not integration"` | **259 passed**, 1 skipped, 3 deselected |
| `npm run build` (frontend) | **OK** |
| `docker compose -f compose.portfolio.yaml config` | **OK** |
| Gitleaks `main` | **81 commits**, **no leaks found** |

## Docker E2E (2026-12-01, functional hardening)

| Step | Result |
|------|--------|
| Docker daemon | **OK** |
| `compose.portfolio.yaml up --build -d` | **OK** |
| `scripts/e2e_portfolio_compose.py --restart-persistence` | **OVERALL PASS** |
| Frontend `:8080` | **200** |
| Health `gigachat_agent` | **demo**, `status: ok` |
| Voice without login | **401** (STT needs auth + `GIGACHAT_CREDENTIALS`; documented in `docs/PORTFOLIO.md`) |
| Auth / fleet / normal + anomaly diagnose | **OK** (B418HK98/S-0009, F01) |
| RAG `зазор клапан` | **1** hit |
| Demo chat + `prepare_ticket` | **200**, `draft_id` set, `prepare_defect_ticket` → `draft_ready` in tool_trace |
| `GET /api/tickets/drafts/{id}` | **200**, same `draft_id` |
| Backend restart + draft reload | **OK** (volume persisted) |
| Chat history | **4** messages |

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

1. **Ticket confirm → Mock ТОиР** — E2E does not call `POST .../confirm` without explicit operator approval.
2. Rotate any credentials that ever lived on the decommissioned VPS (operator action, outside repo).
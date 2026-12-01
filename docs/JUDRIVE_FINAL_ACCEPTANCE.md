# JUDRIVE — Final Publication and Acceptance

**Date:** 2026-12-01 (UTC+3)  
**Repository:** https://github.com/judogaaa/JUDRIVE

## Publication status

| Check | Result |
|-------|--------|
| GitHub unarchived | **Yes** (`isArchived: false`) |
| Public | **Yes** (`isPrivate: false`) |
| Default branch | **main** |
| Published `main` SHA | **`6ac1ad7`** (includes this report; portfolio tip `6b85fbc`) |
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

## Docker E2E

| Step | Result |
|------|--------|
| Docker daemon | **Unavailable** (`dockerDesktopLinuxEngine` pipe missing) |
| `compose.portfolio.yaml` build/up | **Not executed** (no fabricated E2E) |
| `docker compose -f compose.portfolio.yaml config` | **OK** (earlier validation) |

**To complete E2E locally:** start Docker Desktop, then:

```bash
docker compose -f compose.portfolio.yaml up --build
```

Expect: UI `:8080`, `GET /api/health` → `gigachat_agent: "demo"` without `GIGACHAT_CREDENTIALS`.

## Product acceptance checklist

| Requirement | Status |
|-------------|--------|
| Portfolio Edition on public `main` | **Confirmed** |
| Demo Mode without cloud API keys | **Implemented** (`demo_agent`, compose env) |
| GigaChat optional via env | **Confirmed** (`.env.example`) |
| No VPS/IP/domain in published history | **Confirmed** on `main` |
| No secrets in public refs (gitleaks) | **Confirmed** |
| Other repos / infrastructure | **Not touched** |

## Backup (pre-publication)

`C:\Users\Egor\AppData\Local\Cursor\AgentStores\cursor_agent_stores\u514857940\files\JUDRIVE-backup-20261201-160201\` (`judrive-full.bundle`, `uncommitted.patch`).

## Outstanding (non-blocking)

1. **Docker E2E** when daemon is available.
2. Rotate any credentials that ever lived on the decommissioned VPS (operator action, outside repo).

---

*This report reflects commands actually run on 2026-12-01; Docker E2E is explicitly **not** claimed as passed.*
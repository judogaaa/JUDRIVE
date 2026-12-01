# JUDRIVE — Public Portfolio Edition

## Быстрый старт (Docker)

```bash
git clone https://github.com/judogaaa/JUDRIVE.git
cd JUDRIVE
python scripts/build_portfolio_fleet.py
python scripts/generate_portfolio_manuals.py
docker compose -f compose.portfolio.yaml up --build
```

Откройте http://localhost:8080. API: http://localhost:8090/api/health — `gigachat_agent: "demo"`.

### Демо-кабинет главного механика

- Логин: `demo`
- Пароль: `portfolio-demo12` — **только локальный демо-стенд**. Для любого публичного развёртывания сгенерируйте новый пароль, `CHIEF_PASSWORD_HASH` и `SESSION_SECRET`.

Сгенерируйте свой хеш: `python scripts/hash_chief_password.py` → `CHIEF_PASSWORD_HASH` в `.env`.

## Режимы

| Режим | Переменные | Назначение |
|-------|------------|------------|
| Portfolio demo | `DEMO_MODE=true`, без `GIGACHAT_CREDENTIALS` | Детерминированный агент, полный UI+RAG+заявки |
| Live AI | `GIGACHAT_CREDENTIALS`, `DEMO_MODE=false` | GigaChat-агент и STT |

**Голос (STT):** в portfolio compose без `GIGACHAT_CREDENTIALS` endpoint `/api/voice/transcribe` после входа возвращает **503** («GIGACHAT_CREDENTIALS не настроен»). Без входа — **401**. Это ожидаемо; текстовый demo-агент и UI работают без облака.

## Данные

- Парк: `data/portfolio/vehicles.json` (synthetic, без ПДн).
- Руководства: `materials/portfolio_manuals/` — короткие демо-PDF для RAG, без оригинальных РЭ заказчика.
- Полный хакатонный mock остаётся в `vendor/neurodvs_mock` без изменений.

## Безопасность и история Git

- Секреты — только в `.env` (в `.gitignore`).
- Для очистки истории от старых артефактов инфраструктуры: см. `scripts/portfolio_scrub_history.md`.
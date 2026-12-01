# Очистка истории Git (portfolio)

Выполняйте **локально** после бэкапа. Затрагивает только репозиторий JUDRIVE.

## Рекомендуемый инструмент

```bash
pip install git-filter-repo
```

## Удалить из всей истории

- `.env`, `*.pem`, `e2e/storage-state.json`
- `submission/JUDRIVE_usage_cost_*.xlsx` (при необходимости)
- Любые файлы с VPS/доменами, если обнаружены post-scan

Пример:

```bash
git filter-repo --invert-paths \
  --path .env \
  --path e2e/storage-state.json \
  --force
```

После — `git push --force-all` (согласовать с соавторами).

## Проверка

```bash
gitleaks detect --source . -v
```
# Runbook

## Як запустити

```bash
cp .env.example .env   # впишіть APP_ENV=local
make run
```

## Як перевірити, що сервіс живий

```bash
curl http://127.0.0.1:8000/health
```

Очікуваний вивід: `{"status":"ok","version":"0.1.1"}`. Якщо команда мовчить або віддає помилку, дивіться логи нижче.

## Де логи

Сервіс пише логи в стандартний вивід. Локально це термінал, де запущено `make run`; щоб зберегти їх у файл:

```bash
make run 2>&1 | tee app.log
```

У контейнері:

```bash
docker logs $(docker ps -q --filter ancestor=ghcr.io/davydshmyhelskyi/engineering-culture-2026-shmyhelskyi)
```

Подробніший рівень: `APP_LOG_LEVEL=debug make run`.

## Як відкотити реліз

Повна процедура в [docs/rollback.md](rollback.md). Відкат починається з запуску попереднього тегу:

```bash
%s
```

У відповіді `/health` має бути версія попереднього релізу.
docker run --rm -p 8000:8000 ghcr.io/davydshmyhelskyi/engineering-culture-2026-shmyhelskyi:v0.1.0

## Логи та стан

- Логи — JSON-рядки в stdout процесу (`make run > service.log 2>&1`), по
  одному на запит: `grep '"level": "error"' service.log`.
- Поточний стан: `curl -s http://127.0.0.1:8000/metrics` (лічильники
  скидаються при перезапуску) і `python3 tools/healthcheck.py http://127.0.0.1:8000`.

## Сервіс віддає 500

Як побачити, що сервіс почав віддавати 500, і що зробити першим.

```bash
curl -s http://127.0.0.1:8000/metrics
grep '"status": 500' service.log | head -3
grep -B2 -A8 Traceback service.log | tail -20
```

Перше, що робимо: знаходимо останню злиту зміну (`git log --oneline -5 main`) і відкочуємо її
окремою гілкою через pull request: `git revert --no-edit <хеш>`. Прямий push у `main` заборонений.
Після злиття перезапускаємо сервіс і перевіряємо його:

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
python3 tools/load.py --seconds 120
```

У звіті скрипта не має бути рядка 500. Розбір аварії записуємо в `docs/postmortems/`.


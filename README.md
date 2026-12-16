[![CI](https://github.com/DavydShmyhelskyi/engineering-culture-2026-shmyhelskyi/actions/workflows/ci.yml/badge.svg)](https://github.com/DavydShmyhelskyi/engineering-culture-2026-shmyhelskyi/actions/workflows/ci.yml)

# Бюро знахідок

## Призначення

Бюро знахідок це невеликий веб-сервіс для обліку знайдених речей. Той, хто знайшов річ, заводить запис із назвою та описом, а черговий переглядає список, фільтрує його за статусом і закриває запис, коли річ повернено власнику. Записи зберігаються в пам’яті процесу, тому після перезапуску зникають. Сервіс навчальний і не призначений для промислового використання.

## Вимоги

- Python 3.12 або новіший (`python3 --version`)
- `make` і `git`
- Docker, лише для запуску образу з релізу та `make build`

## Запуск

На чистому клоні:

```bash
git clone https://github.com/DavydShmyhelskyi/engineering-culture-2026-shmyhelskyi.git
cd engineering-culture-2026-shmyhelskyi
cp .env.example .env
```

Відкрийте `.env` і впишіть `APP_ENV=local`: без цієї змінної сервіс не стартує. `INTERNAL_API_KEY` потрібен лише для `/summary`. Далі:

```bash
make run
```

`make run` сам створює `.venv` і ставить залежності. Щоб переконатись, що сервіс живий, у другому терміналі виконайте:

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь: `{"status":"ok","version":"0.1.1"}`.

### Запуск з релізу

Готовий образ без клонування:

```bash
%s
```
docker run --rm -p 8000:8000 ghcr.io/davydshmyhelskyi/engineering-culture-2026-shmyhelskyi:v0.1.0
## Конфігурація

Скопіюйте `.env.example` у `.env` і заповніть значення. Порожнє значення означає значення за замовчуванням, окрім змінних без нього.

| Змінна | Що робить | За замовчуванням |
| --- | --- | --- |
| `APP_ENV` | назва оточення, обов’язкова (`local` для розробки) | немає, без неї сервіс не стартує |
| `APP_NAME` | назва сервісу | `Starter Service` |
| `APP_HOST` | адреса, яку слухає сервіс | `127.0.0.1` |
| `APP_PORT` | порт | `8000` |
| `APP_LOG_LEVEL` | рівень логування | `info` |
| `APP_RELOAD` | перезапуск при зміні коду (`make run` вмикає сам) | `0` |
| `INTERNAL_API_KEY` | ключ до `/summary` у заголовку `X-Internal-Key` | немає, без нього `/summary` дає 503 |

## Тести

```bash
make test
```

У відповідь побачите крапки прогону і підсумок на зразок `76 passed`. Лінтер: `make lint`.

## Документація

- Сайт: https://davydshmyhelskyi.github.io/engineering-culture-2026-shmyhelskyi/
- Каталог [docs/](docs/): [runbook](docs/runbook.md), [відкат релізу](docs/rollback.md), [безпека](docs/security.md)
- Інтерактивна документація API після запуску: http://127.0.0.1:8000/docs

### API

- `PATCH /items/{id}`: змінити title, description або status
- `DELETE /items/{id}`: прибрати помилково створений запис
- `GET /items?status=done&sort=-created_at`: фільтр за статусом і сортування за датою


- `GET /items?q=текст`: пошук підрядка в назві без урахування регістру, працює разом із `status`
- `GET /reports/summary`: підсумок за статусами
- `GET /reports/export.csv`: вивантаження списку у CSV
- `GET /metrics`: лічильники запитів і p95 у JSON

### Якщо порт 8000 зайнятий

Запустіть сервіс на іншому порту: `APP_PORT=8001 make run`, і звертайтеся до `http://127.0.0.1:8001`.

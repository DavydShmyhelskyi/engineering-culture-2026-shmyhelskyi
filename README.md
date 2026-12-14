[![CI](https://github.com/DavydShmyhelskyi/engineering-culture-2026-shmyhelskyi/actions/workflows/ci.yml/badge.svg)](https://github.com/DavydShmyhelskyi/engineering-culture-2026-shmyhelskyi/actions/workflows/ci.yml)

# Бюро знахідок

Невеликий веб-сервіс для обліку знайдених речей. Той, хто знайшов річ, заводить запис із назвою та описом. Той, хто загубив, переглядає список. Статус показує, що з річчю: `new` (щойно принесли), `in_progress` (шукаємо власника), `done` (віддали власнику). Усі дані вигадані.

## Що потрібно

Python 3.12 або новіший і `make`. Або відкрийте репозиторій у GitHub Codespaces.

## Запуск

```bash
make run
curl http://127.0.0.1:8000/health
```

Документація API: http://127.0.0.1:8000/docs

## Тести і лінтер

```bash
make test
make lint
```

## Змінні оточення

Скопіюйте `.env.example` у `.env`. Порожнє значення означає значення за замовчуванням. Файл `.env` у git не потрапляє.

| Змінна | Що робить | За замовчуванням |
| --- | --- | --- |
| `APP_NAME` | назва сервісу | `Starter Service` |
| `APP_ENV` | назва оточення | `local` |
| `APP_HOST` | адреса сервісу | `127.0.0.1` |
| `APP_PORT` | порт | `8000` |
| `APP_LOG_LEVEL` | рівень логування | `info` |
| `APP_RELOAD` | перезапуск при зміні коду | `0` |

## API

- `PATCH /items/{id}`: змінити title, description або status
- `DELETE /items/{id}`: прибрати помилково створений запис
- `GET /items?status=done&sort=-created_at`: фільтр за статусом і сортування за датою


## Запуск з релізу

```
docker run --rm -p 8000:8000 ghcr.io/davydshmyhelskyi/engineering-culture-2026-shmyhelskyi:v0.1.0
curl http://127.0.0.1:8000/health
```

На Mac з Apple Silicon додайте `--platform linux/amd64` одразу після `run`: образ збирається під `linux/amd64`.

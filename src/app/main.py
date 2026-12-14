"""HTTP-шар сервісу: чотири ендпойнти і нічого зайвого."""

import json
import logging
import sys
import time
import uuid
from collections import Counter, deque
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Request

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus, ItemUpdate
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

logger = logging.getLogger("app")
logger.setLevel(logging.INFO)
if not logger.handlers:
    _handler = logging.StreamHandler(sys.stdout)
    _handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(_handler)
    logger.propagate = False

# Лічильники живуть у пам'яті процесу і скидаються при перезапуску.
_counters = {"requests_total": 0, "errors_total": 0}
_status_codes: Counter = Counter()
_durations: deque = deque(maxlen=5000)


def log_event(event: str, level: str = "info", **fields) -> None:
    """Пише одну JSON-подію в stdout."""
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "event": event,
        **fields,
    }
    logger.log(
        getattr(logging, level.upper()),
        json.dumps(record, ensure_ascii=False),
    )


def _record(
    request: Request, request_id: str, status: int, start: float, error: str | None = None
) -> None:
    """Оновлює лічильники й пише подію request."""
    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    _counters["requests_total"] += 1
    if status >= 500:
        _counters["errors_total"] += 1
    _status_codes[str(status)] += 1
    _durations.append(duration_ms)
    level = "error" if status >= 500 else "warning" if status >= 400 else "info"
    extra = {"error": error} if error else {}
    log_event(
        "request",
        level,
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        status=status,
        duration_ms=duration_ms,
        **extra,
    )


@app.middleware("http")
async def observe(request: Request, call_next):
    """Додає request_id, міряє час і пише структурований лог."""
    request_id = uuid.uuid4().hex[:8]
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as exc:
        _record(request, request_id, 500, start, type(exc).__name__)
        raise
    _record(request, request_id, response.status_code, start)
    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/metrics")
def metrics() -> dict:
    """Лічильники запитів з моменту старту процесу."""
    ordered = sorted(_durations)
    p95 = ordered[int(0.95 * (len(ordered) - 1))] if ordered else 0.0
    return {
        "requests_total": _counters["requests_total"],
        "errors_total": _counters["errors_total"],
        "status_codes": dict(_status_codes),
        "duration_ms_p95": p95,
    }


log_event("service.start", app=settings.app_name, env=settings.app_env)
app.include_router(summary_router)
app.include_router(reports_router)


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None, sort: str = "created_at", q: str | None = None
) -> list[Item]:
    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    if q:
        needle = q.lower()
        items = [item for item in items if needle in item.title.lower()]
    newest_first = sort.startswith("-")
    field = sort.lstrip("-")
    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")
    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    log_event("item.created", item_id=item.id)
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate) -> Item:
    item = storage.update(item_id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> None:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")

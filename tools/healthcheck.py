"""Перевірка живості сервісу.

Використання: python3 tools/healthcheck.py http://127.0.0.1:8000
Код виходу 0 — сервіс відповів 200 на /health, інакше 1 (2 — не вказано адресу).
"""

import sys
import urllib.error
import urllib.request


def main() -> int:
    if len(sys.argv) < 2:
        print("Використання: healthcheck.py <базовий URL>", file=sys.stderr)
        return 2
    url = sys.argv[1].rstrip("/") + "/health"
    try:
        with urllib.request.urlopen(url, timeout=3) as resp:
            if resp.status == 200:
                print(f"OK {url}")
                return 0
            print(f"FAIL {url}: статус {resp.status}", file=sys.stderr)
            return 1
    except (urllib.error.URLError, OSError) as exc:
        print(f"FAIL {url}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

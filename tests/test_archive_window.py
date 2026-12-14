"""Тести вікна звернень: поведінка після оновлення вікна."""

from app import archive


def test_observe_after_window_rotation_does_not_fail(monkeypatch):
    window = archive.RecentWindow()
    now = [window._started]
    monkeypatch.setattr(archive.time, "monotonic", lambda: now[0])
    for _ in range(3):
        window.observe(5)
    now[0] += archive.WINDOW_SECONDS + 1
    results = [window.observe(5) for _ in range(9)]
    assert all(r is None or isinstance(r, float) for r in results)

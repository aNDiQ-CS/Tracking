"""Листание слайдов через эмуляцию клавиш или HTTP."""
from __future__ import annotations

import logging
import threading
import time
from abc import ABC, abstractmethod

from sirius_tracker.core.events import Events, bus

log = logging.getLogger(__name__)


class SlideBackend(ABC):
    @abstractmethod
    def next(self) -> None: ...
    @abstractmethod
    def prev(self) -> None: ...


class KeypressBackend(SlideBackend):
    def __init__(self, next_key="right", prev_key="left"):
        self._next_key = next_key
        self._prev_key = prev_key
        self._kb = None

    def _lazy(self):
        if self._kb is None:
            try:
                from pynput.keyboard import Controller, Key
            except ImportError as e:
                raise RuntimeError("pynput не установлен") from e
            self._kb = Controller()
            self._Key = Key
        return self._kb

    def _press(self, key_name):
        kb = self._lazy()
        key = getattr(self._Key, key_name, None) or key_name
        kb.press(key)
        kb.release(key)

    def next(self) -> None:
        self._press(self._next_key)

    def prev(self) -> None:
        self._press(self._prev_key)


class HttpBackend(SlideBackend):
    def __init__(self, base_url="http://127.0.0.1:8080"):
        self._base_url = base_url.rstrip("/")

    def next(self):
        self._post("/api/slide/next")

    def prev(self):
        self._post("/api/slide/prev")

    def _post(self, path):
        try:
            import urllib.request
            req = urllib.request.Request(self._base_url + path, method="POST")
            urllib.request.urlopen(req, timeout=1.0)
        except Exception:
            log.exception("HttpBackend: ошибка POST")


class SlideController:
    MIN_INTERVAL = 0.25

    def __init__(self, cfg) -> None:
        method = cfg.presentation.method
        if method == "keypress":
            self._backend: SlideBackend = KeypressBackend(
                next_key=cfg.presentation.next_key,
                prev_key=cfg.presentation.prev_key,
            )
        elif method == "http":
            self._backend = HttpBackend(base_url=f"http://127.0.0.1:{cfg.web.port}")
        else:
            raise ValueError(f"Неизвестный метод презентации: {method}")
        self._slide = 1
        self._total = 0
        self._last_ts = 0.0
        self._lock = threading.Lock()

    @property
    def slide(self) -> int:
        return self._slide

    @property
    def total(self) -> int:
        return self._total

    def set_total(self, n: int) -> None:
        self._total = max(0, int(n))

    def next(self) -> None:
        with self._lock:
            if time.time() - self._last_ts < self.MIN_INTERVAL:
                return
            self._last_ts = time.time()
            if self._total and self._slide >= self._total:
                return
            self._backend.next()
            self._slide += 1
        self._publish()

    def prev(self) -> None:
        with self._lock:
            if time.time() - self._last_ts < self.MIN_INTERVAL:
                return
            self._last_ts = time.time()
            if self._slide <= 1:
                return
            self._backend.prev()
            self._slide -= 1
        self._publish()

    def reset(self) -> None:
        self._slide = 1
        self._publish()

    def _publish(self) -> None:
        bus.publish(Events.SLIDE_CHANGED, {
            "slide": self._slide, "total": self._total, "ts": time.time(),
        })

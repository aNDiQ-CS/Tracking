"""Запись видео в отдельном потоке с overlay."""
from __future__ import annotations

import logging
import queue
import threading
import time
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

from sirius_tracker.core.events import Events, bus

log = logging.getLogger(__name__)


class VideoRecorder:
    def __init__(self, cfg) -> None:
        self._cfg = cfg
        self._out_dir = Path(cfg.recording.output_dir)
        self._out_dir.mkdir(parents=True, exist_ok=True)
        self._codec = cfg.recording.codec
        self._ext = cfg.recording.extension
        self._max_duration = float(cfg.recording.max_duration)
        self._writer: cv2.VideoWriter | None = None
        self._started_at: float | None = None
        self._current_path: Path | None = None
        self._fps: int = int(cfg.camera.fps)
        self._q: queue.Queue[np.ndarray] = queue.Queue(maxsize=120)
        self._thread: threading.Thread | None = None
        self._running = False
        self.overlay = True

    @property
    def is_recording(self) -> bool:
        return self._writer is not None or self._running

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(
            target=self._writer_loop, name="RecorderThread", daemon=True
        )
        self._thread.start()

    def stop(self) -> None:
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=2.0)
        self._close_writer(publish=True)

    def submit(self, frame: np.ndarray, target_bbox=None, fps_hint=None) -> None:
        if not self._running:
            return
        if self.overlay:
            frame = self._draw_overlay(frame, target_bbox, fps_hint)
        try:
            self._q.put_nowait(frame)
        except queue.Full:
            log.warning("Очередь записи переполнена, дроп кадра")

    def _writer_loop(self) -> None:
        while self._running or not self._q.empty():
            try:
                frame = self._q.get(timeout=0.2)
            except queue.Empty:
                continue
            if self._writer is None:
                self._open_writer(frame.shape[1], frame.shape[0])
            if self._started_at is not None and time.time() - self._started_at > self._max_duration:
                self._close_writer(publish=False)
                self._open_writer(frame.shape[1], frame.shape[0])
            assert self._writer is not None
            self._writer.write(frame)

    def _open_writer(self, w: int, h: int) -> None:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = self._out_dir / f"sirius_{ts}.{self._ext}"
        fourcc = cv2.VideoWriter_fourcc(*self._codec)
        self._writer = cv2.VideoWriter(str(path), fourcc, self._fps, (w, h))
        if not self._writer.isOpened():
            log.error("Не удалось открыть VideoWriter для %s", path)
            self._writer = None
            return
        self._started_at = time.time()
        self._current_path = path
        log.info("Запись → %s", path)
        bus.publish(Events.RECORDING_STARTED, {"path": str(path)})

    def _close_writer(self, publish: bool) -> None:
        if self._writer is None:
            return
        self._writer.release()
        if publish and self._current_path is not None:
            bus.publish(Events.RECORDING_STOPPED, {"path": str(self._current_path)})
            log.info("Запись закрыта: %s", self._current_path)
        self._writer = None
        self._started_at = None
        self._current_path = None

    @staticmethod
    def _draw_overlay(frame, bbox, fps_hint):
        out = frame.copy()
        if bbox is not None:
            x, y, w, h = bbox
            cv2.rectangle(out, (x, y), (x + w, y + h), (0, 220, 0), 2)
        cv2.circle(out, (20, 25), 8, (0, 0, 230), -1)
        cv2.putText(out, "REC", (35, 32),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 230), 2, cv2.LINE_AA)
        if fps_hint is not None:
            cv2.putText(out, f"{fps_hint:4.1f} FPS", (out.shape[1] - 130, 32),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (230, 230, 230), 2, cv2.LINE_AA)
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(out, ts, (20, out.shape[0] - 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (230, 230, 230), 1, cv2.LINE_AA)
        return out

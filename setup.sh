"""Гибридный трекер: раз в N кадров YOLO, между ними CSRT."""
from __future__ import annotations

import logging
import time
from dataclasses import dataclass

import cv2
import numpy as np

from sirius_tracker.core.events import Events, bus

log = logging.getLogger(__name__)


@dataclass
class Target:
    x: int; y: int; w: int; h: int; confidence: float

    @property
    def cx(self) -> float:
        return self.x + self.w / 2.0

    @property
    def cy(self) -> float:
        return self.y + self.h / 2.0

    def to_dict(self) -> dict:
        return {
            "x": self.x, "y": self.y, "w": self.w, "h": self.h,
            "cx": self.cx, "cy": self.cy,
            "confidence": round(self.confidence, 3),
        }


class PersonTracker:
    def __init__(self, cfg) -> None:
        self._cfg = cfg
        self._frame_idx = 0
        self._detect_every = max(1, int(cfg.tracking.detect_every))
        self._conf = float(cfg.tracking.confidence)
        self._lock = bool(cfg.tracking.lock)
        self._last_target: Target | None = None
        self._csrt: cv2.Tracker | None = None
        self._model = None

    def _load_model(self):
        if self._model is not None:
            return self._model
        try:
            from ultralytics import YOLO
        except ImportError as e:
            raise RuntimeError("ultralytics не установлен") from e
        log.info("Загружаю модель YOLO: %s", self._cfg.tracking.model)
        self._model = YOLO(self._cfg.tracking.model)
        return self._model

    def process(self, frame: np.ndarray) -> Target | None:
        h, w = frame.shape[:2]
        self._frame_idx += 1
        need_detect = (
            self._last_target is None or self._csrt is None
            or self._frame_idx % self._detect_every == 0
        )
        target: Target | None = None
        if need_detect:
            target = self._detect(frame)
            if target is not None:
                self._start_csrt(frame, target)
        else:
            target = self._update_csrt(frame)
            if target is None:
                self._last_target = None
                self._csrt = None
        if target is not None:
            if self._last_target is None:
                bus.publish(Events.PERSON_DETECTED, {"target": target.to_dict()})
            bus.publish(Events.TRACKING_STATE, {
                "target": target.to_dict(),
                "frame_w": w, "frame_h": h, "ts": time.time(),
            })
            self._last_target = target
        elif self._last_target is not None:
            bus.publish(Events.PERSON_LOST, {})
            self._last_target = None
        return target

    def _detect(self, frame: np.ndarray) -> Target | None:
        model = self._load_model()
        results = model.predict(frame, conf=self._conf, classes=[0], verbose=False)
        if not results or results[0].boxes is None or len(results[0].boxes) == 0:
            return None
        boxes = results[0].boxes
        xyxy = boxes.xyxy.cpu().numpy()
        confs = boxes.conf.cpu().numpy()
        if self._lock and self._last_target is not None:
            prev_cx, prev_cy = self._last_target.cx, self._last_target.cy
            centers = np.column_stack([(xyxy[:, 0] + xyxy[:, 2]) / 2,
                                       (xyxy[:, 1] + xyxy[:, 3]) / 2])
            dists = np.hypot(centers[:, 0] - prev_cx, centers[:, 1] - prev_cy)
            idx = int(np.argmin(dists))
        else:
            areas = (xyxy[:, 2] - xyxy[:, 0]) * (xyxy[:, 3] - xyxy[:, 1])
            idx = int(np.argmax(areas))
        x1, y1, x2, y2 = xyxy[idx]
        return Target(
            x=int(x1), y=int(y1),
            w=int(x2 - x1), h=int(y2 - y1),
            confidence=float(confs[idx]),
        )

    def _start_csrt(self, frame: np.ndarray, t: Target) -> None:
        try:
            self._csrt = cv2.TrackerCSRT_create()
        except AttributeError:
            self._csrt = cv2.legacy.TrackerCSRT_create()  # type: ignore[attr-defined]
        self._csrt.init(frame, (t.x, t.y, t.w, t.h))

    def _update_csrt(self, frame: np.ndarray) -> Target | None:
        assert self._csrt is not None and self._last_target is not None
        ok, bbox = self._csrt.update(frame)
        if not ok:
            return None
        x, y, w, h = [int(v) for v in bbox]
        fh, fw = frame.shape[:2]
        if w < 20 or h < 20 or x < 0 or y < 0 or x + w > fw or y + h > fh:
            return None
        return Target(x=x, y=y, w=w, h=h, confidence=self._last_target.confidence)

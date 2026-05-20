"""P-контроллер: координаты цели в кадре → углы серв.

Держит центр обнаруженного человека в центре кадра. Между шагами
ограничивает максимальную скорость (max_step_deg) — спасает от
рывков. В мёртвой зоне deadzone — не двигаемся, экономим ресурс серв
и убираем «жужжание» от шумных координат.
"""
from __future__ import annotations

import logging
import time
from dataclasses import dataclass

from sirius_tracker.core.events import Events, bus
from sirius_tracker.servo.driver import PanTiltDriver

log = logging.getLogger(__name__)


@dataclass
class ControllerState:
    pan_deg: float
    tilt_deg: float
    active: bool


class PanTiltController:
    def __init__(self, driver: PanTiltDriver, cfg) -> None:
        self._drv = driver
        self._cfg = cfg
        self._kp = 0.6
        self._deadzone = float(cfg.servo.deadzone)
        self._max_step = float(cfg.servo.max_step_deg)
        # Приблизительный FOV для типовых камер RPi Cam v1/v2
        self._h_fov = 62.0
        self._v_fov = 48.0
        self._last_move_ts = 0.0
        self._active = False

    def update(self, target_cx: float | None, target_cy: float | None,
               frame_w: int, frame_h: int) -> None:
        if target_cx is None or target_cy is None:
            self._active = False
            return
        ex = (target_cx - frame_w / 2.0) / frame_w
        ey = (target_cy - frame_h / 2.0) / frame_h
        if abs(ex) < self._deadzone and abs(ey) < self._deadzone:
            self._active = False
            return
        d_pan = self._kp * ex * self._h_fov
        d_tilt = self._kp * ey * self._v_fov
        d_pan = max(-self._max_step, min(self._max_step, d_pan))
        d_tilt = max(-self._max_step, min(self._max_step, d_tilt))
        new_pan = self._drv.pan + d_pan
        new_tilt = self._drv.tilt + d_tilt
        self._drv.move_to(new_pan, new_tilt)
        self._active = True
        now = time.time()
        if now - self._last_move_ts > 0.1:
            bus.publish(Events.SERVO_MOVED, {
                "pan": round(self._drv.pan, 2),
                "tilt": round(self._drv.tilt, 2),
                "ts": now,
            })
            self._last_move_ts = now

    def center(self) -> None:
        self._drv.center()
        self._active = False
        bus.publish(Events.SERVO_MOVED, {
            "pan": self._drv.pan, "tilt": self._drv.tilt, "ts": time.time(),
        })

    def nudge(self, d_pan: float = 0, d_tilt: float = 0) -> None:
        self._drv.move_to(self._drv.pan + d_pan, self._drv.tilt + d_tilt)
        bus.publish(Events.SERVO_MOVED, {
            "pan": self._drv.pan, "tilt": self._drv.tilt, "ts": time.time(),
        })

    def state(self) -> ControllerState:
        return ControllerState(
            pan_deg=self._drv.pan, tilt_deg=self._drv.tilt, active=self._active,
        )

    def close(self) -> None:
        self._drv.close()

"""Быстрый тест камеры — измеряет FPS и сохраняет один кадр."""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import cv2

from sirius_tracker.core.config import load_config
from sirius_tracker.vision.camera import build_camera


def main():
    cfg = load_config()
    print(f"backend: {cfg.camera.backend}")
    print(f"target: {cfg.camera.width}x{cfg.camera.height} @ {cfg.camera.fps} fps")

    cam = build_camera(cfg)
    cam.start()
    print("Прогрев камеры (1 сек)...")
    time.sleep(1.0)

    frames = 0
    start = time.time()
    last_frame = None
    while frames < 60:
        frame = cam.read()
        if frame is None:
            time.sleep(0.01)
            continue
        last_frame = frame
        frames += 1
    elapsed = time.time() - start
    fps = frames / elapsed if elapsed > 0 else 0.0
    print(f"\nFPS: {fps:.1f} ({frames} кадров за {elapsed:.2f} сек)")

    if last_frame is not None:
        out_path = ROOT / "camera_test.jpg"
        cv2.imwrite(str(out_path), last_frame)
        print(f"Кадр сохранён: {out_path}")
    cam.stop()


if __name__ == "__main__":
    main()

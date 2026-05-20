"""Интерактивная калибровка серв.

Когда запускать: после первой сборки механики (Pi + сервы + кронштейн).
Скрипт прогоняет сервы по крайним точкам и спрашивает, всё ли правильно.
"""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sirius_tracker.core.config import load_config
from sirius_tracker.servo.driver import build_servo_driver


def ask(question: str) -> bool:
    return input(f"{question} [y/n] ").strip().lower() in ("y", "д", "yes", "да")


def main():
    cfg = load_config()
    print(f"\nDriver: {cfg.servo.driver}")
    print(f"pan=GPIO{cfg.servo.pan_gpio}, tilt=GPIO{cfg.servo.tilt_gpio}")
    print(f"pan: {cfg.servo.pan_min}..{cfg.servo.pan_max} (center {cfg.servo.pan_center})")
    print(f"tilt: {cfg.servo.tilt_min}..{cfg.servo.tilt_max} (center {cfg.servo.tilt_center})\n")

    drv = build_servo_driver(cfg)
    try:
        print("→ Центрирую...")
        drv.center()
        time.sleep(1.5)
        if not ask("Камера смотрит ПРЯМО, без перекоса?"):
            print("  Поправьте pan_center/tilt_center в config/default.yaml")

        print("\n→ Pan в крайнее левое...")
        drv.move_to(cfg.servo.pan_min, cfg.servo.tilt_center)
        time.sleep(1.5)
        if not ask("Серва дошла без рывков и стука?"):
            print(f"  Увеличьте pan_min (текущий: {cfg.servo.pan_min})")

        print("→ Pan в крайнее правое...")
        drv.move_to(cfg.servo.pan_max, cfg.servo.tilt_center)
        time.sleep(1.5)
        if not ask("Серва дошла без рывков?"):
            print(f"  Уменьшите pan_max (текущий: {cfg.servo.pan_max})")

        print("\n→ Tilt вверх...")
        drv.move_to(cfg.servo.pan_center, cfg.servo.tilt_min)
        time.sleep(1.5)
        if not ask("Серва дошла без рывков?"):
            print(f"  Увеличьте tilt_min (текущий: {cfg.servo.tilt_min})")

        print("→ Tilt вниз...")
        drv.move_to(cfg.servo.pan_center, cfg.servo.tilt_max)
        time.sleep(1.5)
        if not ask("Серва дошла без рывков?"):
            print(f"  Уменьшите tilt_max (текущий: {cfg.servo.tilt_max})")

        print("\n→ Возвращаю в центр.")
        drv.center()
        time.sleep(1)

        print("\nПроверка направления pan:")
        print("  Сейчас увеличу pan на 30°. Камера должна повернуться ВПРАВО (от наблюдателя).")
        drv.move_to(cfg.servo.pan_center + 30, cfg.servo.tilt_center)
        time.sleep(1.5)
        if not ask("Камера повернулась вправо?"):
            print("  Поменяйте знак Kp в controller.py или разверните серву физически.")
        drv.center()
    finally:
        drv.close()
        print("\nКалибровка завершена.")


if __name__ == "__main__":
    main()

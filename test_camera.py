#!/usr/bin/env bash
# ============================================================================
#  diagnose_servo.sh — проверка подключения серв к GPIO на Pi 5
# ============================================================================
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

echo "==============================================="
echo "  Sirius Tracker — диагностика серв (GPIO)"
echo "==============================================="
echo ""

echo "==> 1. Системная liblgpio"
if ldconfig -p 2>/dev/null | grep -q "liblgpio.so"; then
    echo "   ✓ liblgpio есть"
else
    echo "   ✗ liblgpio НЕТ. bash scripts/install_lgpio.sh"
    exit 1
fi
echo ""

echo "==> 2. Группа gpio"
if groups "$USER" | grep -qw gpio; then
    echo "   ✓ $USER в группе gpio"
else
    echo "   ✗ $USER НЕ в gpio. sudo usermod -aG gpio $USER, потом перелогиньтесь"
fi
echo ""

echo "==> 3. Активный venv"
if [ -z "${VIRTUAL_ENV:-}" ]; then
    if [ -d "$PROJECT_DIR/.venv" ]; then
        source "$PROJECT_DIR/.venv/bin/activate"
    else
        echo "   ✗ venv не найден"
        exit 1
    fi
fi
echo "   Python: $(which python)"
echo ""

echo "==> 4. Python-пакеты"
python - <<'PYCHECK' || exit 1
import sys
ok = True
try:
    import gpiozero; print(f"   ✓ gpiozero {gpiozero.__version__}")
except ImportError as e:
    print(f"   ✗ gpiozero: {e}"); ok = False
try:
    import lgpio; print(f"   ✓ lgpio")
except ImportError as e:
    print(f"   ✗ lgpio: {e}"); ok = False
sys.exit(0 if ok else 1)
PYCHECK
echo ""

echo "==> 5. Тестовое движение серв (по 1 секунде в каждую сторону)"
read -p "   Запустить? [y/N] " confirm
if [[ ! "$confirm" =~ ^[YyДд]$ ]]; then
    echo "   Пропущено."; exit 0
fi

python - <<'PYTEST'
from sirius_tracker.core.config import load_config
from sirius_tracker.servo.driver import build_servo_driver
import time

cfg = load_config()
print(f"   driver={cfg.servo.driver}, pan=GPIO{cfg.servo.pan_gpio}, tilt=GPIO{cfg.servo.tilt_gpio}")
try:
    drv = build_servo_driver(cfg)
except Exception as e:
    print(f"   ✗ Не запустился драйвер:\n      {e}")
    raise SystemExit(1)

print("   Центр..."); drv.center(); time.sleep(1)
print(f"   pan_min ({cfg.servo.pan_min}°)..."); drv.move_to(cfg.servo.pan_min, cfg.servo.tilt_center); time.sleep(1)
print(f"   pan_max ({cfg.servo.pan_max}°)..."); drv.move_to(cfg.servo.pan_max, cfg.servo.tilt_center); time.sleep(1)
print(f"   tilt_min ({cfg.servo.tilt_min}°)..."); drv.move_to(cfg.servo.pan_center, cfg.servo.tilt_min); time.sleep(1)
print(f"   tilt_max ({cfg.servo.tilt_max}°)..."); drv.move_to(cfg.servo.pan_center, cfg.servo.tilt_max); time.sleep(1)
print("   Назад в центр..."); drv.center(); time.sleep(0.5)
drv.close()
print("   ✓ Готово.")
PYTEST

echo ""
echo "==> Если сервы не двигались:"
echo "    - сигнал к GPIO 12 (pan) и GPIO 13 (tilt)"
echo "    - питание серв ОТДЕЛЬНОЕ 5В/2А, не от Pi"
echo "    - общая земля БП серв и Pi"

#!/usr/bin/env bash
# ============================================================================
#  fix_pip.sh — переустановить Python-зависимости в существующем venv
# ----------------------------------------------------------------------------
#  Используйте если венв уже создан, но не все пакеты доставились или
#  pip упал на конфликте версий.
# ============================================================================
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

if [ ! -d ".venv" ]; then
    echo "!! .venv не найден. Сначала запустите setup.sh"
    exit 1
fi

source .venv/bin/activate
python -c "import sys; print('Активный Python:', sys.version.split()[0])"

echo ""
echo "==> Снимаю конфликтные пакеты (если стояли)..."
pip uninstall -y mediapipe mediapipe-silicon 2>/dev/null || true
pip uninstall -y numpy 2>/dev/null || true

echo ""
if ! ldconfig -p 2>/dev/null | grep -q "liblgpio.so"; then
    echo "==> Системная liblgpio не найдена, ставлю..."
    bash "${SCRIPT_DIR}/install_lgpio.sh" || \
        echo "!! liblgpio не установилась — gpiozero не будет работать на Pi 5"
else
    echo "==> liblgpio в системе уже есть."
fi

echo ""
echo "==> Обновляю pip/setuptools/wheel..."
pip install --upgrade pip wheel setuptools

echo ""
echo "==> Ставлю пакеты построчно..."
FAILED=()
while IFS= read -r line; do
    trimmed="$(echo "$line" | sed 's/#.*//' | xargs)"
    [ -z "$trimmed" ] && continue
    echo "  → $trimmed"
    if ! pip install --upgrade "$trimmed"; then
        FAILED+=("$trimmed")
    fi
done < requirements.txt

echo ""
echo "==> Проверка импортов..."
python - <<'PYCHECK'
import importlib
mods = [
    ("flask", "Flask"),
    ("flask_socketio", "Flask-SocketIO"),
    ("numpy", "numpy"),
    ("cv2", "OpenCV"),
    ("ultralytics", "Ultralytics"),
    ("vosk", "Vosk"),
    ("sounddevice", "sounddevice"),
    ("gpiozero", "gpiozero"),
    ("lgpio", "lgpio"),
    ("pynput", "pynput"),
    ("yaml", "PyYAML"),
    ("qrcode", "qrcode"),
]
bad = []
for mod, label in mods:
    try:
        m = importlib.import_module(mod)
        ver = getattr(m, "__version__", "?")
        print(f"  ✓ {label:18s} {ver}")
    except Exception as e:
        print(f"  ✗ {label}: {e}")
        bad.append(label)

import numpy
major = int(numpy.__version__.split(".")[0])
if major < 2:
    print(f"  ⚠  numpy {numpy.__version__} — ожидалась 2.x")
else:
    print(f"  ✓  numpy {numpy.__version__} (2.x — как надо)")

if bad:
    raise SystemExit(1)
PYCHECK

echo ""
if [ ${#FAILED[@]} -eq 0 ]; then
    echo "==> Готово. Запуск:  python -m sirius_tracker"
else
    echo "!! Не поставились: ${FAILED[*]}"
fi

#!/usr/bin/env bash
# ============================================================================
#  install_picamera2_venv.sh — установка picamera2 в venv (для Trixie)
# ----------------------------------------------------------------------------
#  Пробует три стратегии последовательно:
#    A) симлинки на apt-биндинги (быстро, не всегда работает из-за ABI)
#    B) сборка rpi-libcamera в venv (3-5 мин компиляции)
#    C) подсказка: используйте camera.backend: rpicam
# ============================================================================
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

if [ -z "${VIRTUAL_ENV:-}" ]; then
    echo "!! source .venv/bin/activate, а потом этот скрипт"
    exit 1
fi
echo "==> venv: $VIRTUAL_ENV"
python --version

VENV_SITE="$(python -c 'import sysconfig; print(sysconfig.get_paths()["purelib"])')"

check_works() {
    python - <<'PYCHECK' 2>/dev/null
try:
    import libcamera
    from picamera2 import Picamera2
    Picamera2.global_camera_info()
    print("OK")
except Exception:
    raise SystemExit(1)
PYCHECK
}

if check_works >/dev/null 2>&1; then
    echo "==> picamera2 уже работает."
    exit 0
fi

# --- A: симлинки ---
echo "==> План A: симлинки apt-биндингов"
sudo apt-get update -qq
sudo apt-get install -y --fix-missing python3-libcamera python3-kms++ python3-picamera2 libcap-dev 2>&1 | tail -3 || true

SYS_LIBCAMERA=""; SYS_PYKMS=""; SYS_PICAMERA2=""
for syspath in /usr/lib/python3/dist-packages /usr/lib/python3.*/dist-packages; do
    [ -d "$syspath/libcamera" ] && SYS_LIBCAMERA="$syspath/libcamera"
    [ -d "$syspath/pykms" ] && SYS_PYKMS="$syspath/pykms"
    [ -d "$syspath/picamera2" ] && SYS_PICAMERA2="$syspath/picamera2"
done

if [ -n "$SYS_LIBCAMERA" ] && [ -n "$SYS_PICAMERA2" ]; then
    ln -sfn "$SYS_LIBCAMERA" "$VENV_SITE/libcamera"
    ln -sfn "$SYS_PICAMERA2" "$VENV_SITE/picamera2"
    [ -n "$SYS_PYKMS" ] && ln -sfn "$SYS_PYKMS" "$VENV_SITE/pykms"
    pip install --quiet pidng piexif simplejpeg v4l2-python3 tqdm av 2>&1 | tail -1 || true
    if check_works >/dev/null 2>&1; then
        echo "  ✓ План A удался"
        python scripts/test_camera.py || true
        exit 0
    fi
    rm -f "$VENV_SITE/libcamera" "$VENV_SITE/picamera2" "$VENV_SITE/pykms"
fi

# --- B: сборка ---
echo "==> План B: сборка rpi-libcamera из исходников"
sudo apt-get install -y --fix-missing \
    libcamera-dev libcamera-tools libdrm-dev libfmt-dev \
    libkms++-dev libkmsxx-dev \
    meson ninja-build pkg-config \
    python3-jinja2 python3-ply python3-yaml 2>&1 | tail -3

if pkg-config --exists libcamera; then
    pip install --upgrade pip wheel setuptools meson-python jinja2 ply pyyaml
    if pip install rpi-libcamera && pip install picamera2; then
        if check_works >/dev/null 2>&1; then
            echo "  ✓ План B удался"
            python scripts/test_camera.py || true
            exit 0
        fi
    fi
fi

# --- C: фолбэк на rpicam ---
echo ""
echo "==============================================================="
echo "  Сборка picamera2 в venv не удалась."
echo ""
echo "  Используйте rpicam-бэкенд — он работает без Python-биндингов:"
echo ""
echo "      В config/default.yaml:"
echo "        camera:"
echo "          backend: rpicam"
echo ""
echo "  Или разово: SIRIUS_CAMERA_BACKEND=rpicam python -m sirius_tracker"
echo "==============================================================="
exit 1

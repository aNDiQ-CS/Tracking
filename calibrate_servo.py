#!/usr/bin/env bash
# ============================================================================
#  install_lgpio.sh — установка системной liblgpio для GPIO на Pi 5
# ----------------------------------------------------------------------------
#  На Pi 5 новый GPIO-чип RP1. gpiozero для управления им использует
#  биндинг lgpio, который требует системной C-библиотеки liblgpio.
#  На Bookworm она есть как `liblgpio-dev` через apt. На Trixie пакет
#  может отсутствовать — собираем из исходников joan2937/lg.
# ============================================================================
set -uo pipefail

if ldconfig -p 2>/dev/null | grep -q "liblgpio.so"; then
    echo "==> liblgpio уже установлена."
    exit 0
fi

echo "==> liblgpio не найдена, пытаюсь установить..."

echo "==> Попытка 1: apt install liblgpio-dev"
if sudo apt-get install -y liblgpio-dev python3-lgpio swig build-essential 2>/dev/null; then
    if ldconfig -p | grep -q "liblgpio.so"; then
        echo "==> Успех: liblgpio установлена через apt."
        exit 0
    fi
fi

echo "==> apt не помог. Собираю из исходников github.com/joan2937/lg"
sudo apt-get install -y swig build-essential wget unzip python3-dev python3-setuptools \
    || { echo "!! Не удалось поставить инструменты сборки"; exit 1; }

BUILD_DIR="$(mktemp -d)"
cd "$BUILD_DIR"
wget -q https://github.com/joan2937/lg/archive/refs/heads/master.zip -O lg.zip \
    || { echo "!! Не скачал исходники"; exit 1; }
unzip -q lg.zip
cd lg-master
make && sudo make install || {
    echo "!! make install упал. Покажите вывод выше для диагностики."
    exit 1
}
sudo ldconfig
cd / && rm -rf "$BUILD_DIR"

if ldconfig -p | grep -q "liblgpio.so"; then
    echo "==> Успех: liblgpio собрана из исходников."
    echo "    Теперь в venv можно ставить:  pip install lgpio"
    exit 0
fi
echo "!! liblgpio.so не появилась после установки."
exit 1

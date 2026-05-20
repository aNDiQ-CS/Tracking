# Sirius Tracker — гайд развёртывания на новой Raspberry Pi 5

Этот документ — пошаговая инструкция, которая поднимает рабочую систему
с нуля. Все обходные пути и грабли, через которые мы прошли, зашиты в
`setup.sh` и диагностические скрипты — большую часть проблем вам решать
не придётся.

## 1. Что вы получите

- **Слежение за выступающим** — YOLOv8n + CSRT, две сервы на GPIO Pi 5,
  никаких внешних плат.
- **Распознавание жестов** — без MediaPipe, на YOLOv8-pose: hand_right,
  hand_left, hand_up, both_hands_up, arms_crossed.
- **Голос (если есть микрофон)** — Vosk, офлайн, русский, wake-word «сириус».
- **Запись видео** — в `recordings/`, с overlay-разметкой.
- **Листание презентации** — эмулирует стрелки клавиатуры.
- **Веб-сайт на Flask** — дашборд + мобильный пульт по QR.

Всё работает **без интернета** после установки.

## 2. Что нужно на старте

### Железо

| Компонент | Что нужно | Заметки |
|---|---|---|
| Плата | **Raspberry Pi 5** (8 ГБ) | YOLO + Vosk едят ~1.3 ГБ |
| Питание Pi | Официальный БП 27 Вт USB-C | Дешёвые БП дают under-voltage |
| Хранилище | microSD A2 32+ ГБ или NVMe | На SD-карте FPS записи плавает |
| Камера | Любая Pi-камера (CSI) или USB | У нас Waveshare 10299 RPI Camera (F) |
| Сервы | 2× MG90S | SG90 ломаются за 1-2 демо |
| **Питание серв** | **Отдельный БП 5 В / 2 А** | НЕ от 5 В Pi |
| Микрофон | USB или Respeaker (опц.) | Без него голос отключится сам |
| Кронштейн | Готовый pan-tilt-kit | Waveshare Pan-Tilt HAT |

### Схема подключения серв (БЕЗ PCA9685)

Сервы подключаются прямо к GPIO Pi 5 на пины с аппаратным PWM:

```
  Raspberry Pi 5                                    Servos
  ──────────────                                    ──────
  GPIO 12 (pin 32)  ─────────── сигнал ──────────── pan
  GPIO 13 (pin 33)  ─────────── сигнал ──────────── tilt
  GND     (pin 6)   ──────────┐
                              │ ОБЩАЯ ЗЕМЛЯ
  Внешний БП 5 В / 2 А ─┬── V+ 5 В на сервы (красный)
                        └── GND ── общая земля с Pi
```

> **Критическое:** питание серв ТОЛЬКО от отдельного БП 5 В / 2 А, не от
> пина 5V Pi. При старте серва может просадить напряжение на 1 В, и Pi
> уйдёт в ребут.

> **Почему GPIO 12/13:** на Pi 5 четыре пина hardware-PWM — 12, 13, 18, 19,
> в двух независимых контроллерах (PWM0: 12/18, PWM1: 13/19). Берём по
> одному с каждого, чтобы pan и tilt не делили один канал.

### Программная среда

- **Raspberry Pi OS 64-bit** (любая). Скрипт сам определит.
- **Bookworm + Python 3.11** — РЕКОМЕНДУЕТСЯ, всё работает «из коробки».
- **Trixie + Python 3.13** — работает, но `setup.sh` поставит Python 3.11
  через pyenv (15-25 минут компиляции).

## 3. Установка одной командой

### Шаг 1. Подготовка SD-карты

Через Raspberry Pi Imager: OS → Raspberry Pi OS (64-bit) → Bookworm.
В настройках перед прошивкой задайте hostname, пользователя, пароль,
Wi-Fi, SSH. Вставьте карту, подключите камеру, питание, дождитесь
загрузки.

### Шаг 2. Подключение

```bash
ssh <user>@<hostname>.local
```

### Шаг 3. Перенос проекта

```bash
# Вариант А: scp
scp sirius_tracker.zip <user>@<pi>.local:~/
ssh <user>@<pi>.local
cd ~ && unzip sirius_tracker.zip && cd sirius_tracker

# Вариант Б: git clone
git clone <ваш-репо> sirius_tracker
cd sirius_tracker

# Вариант В: USB-флешка
cp -r /media/<user>/<flash>/sirius_tracker ~/
cd ~/sirius_tracker
```

### Шаг 4. Установка

```bash
bash setup.sh
```

| Этап | Что делает | Время |
|---|---|---|
| 1 | Определяет ОС и Python | 1 сек |
| 2 | apt-пакеты (rpicam-apps, picamera2, BLAS) | 2-5 мин |
| 3 | Системная liblgpio | 30 сек |
| 4 | **Только Trixie:** Python 3.11 через pyenv | **15-25 мин** |
| 5 | venv | 5 сек |
| 6 | Python-пакеты построчно | 3-5 мин |
| 7 | Скачивание моделей Vosk (50 МБ) + YOLO (12 МБ) | 1-2 мин |
| 8 | Проверка импортов | 10 сек |

## 4. Запуск и проверка

```bash
source ~/.bashrc                # только на Trixie с pyenv
cd ~/sirius_tracker
source .venv/bin/activate
python -m sirius_tracker
```

В логе появится:
```
INFO sirius: === Sirius Tracker ===
INFO sirius: camera.backend = picamera2
INFO sirius: servo.driver   = gpio
INFO ... GPIOServoDriver запущен: pan=GPIO12, tilt=GPIO13
INFO sirius: Сайт поднят на http://0.0.0.0:8080
```

Откройте `http://<ip-pi>:8080` с любого устройства в той же Wi-Fi.

### Проверки по подсистемам

```bash
python scripts/test_camera.py       # ожидаем 25-30 FPS
bash scripts/diagnose_servo.sh      # проверка GPIO + тестовое движение
python scripts/calibrate_servo.py   # интерактивная калибровка
```

## 5. Если что-то пошло не так

### `Could not find a version that satisfies mediapipe`
В проекте MediaPipe **не используется** — жесты через YOLO-pose. Если
сообщение мелькнуло, главное что установился ultralytics.

### `No module named 'lgpio'` или `LGPIOFactory failed`
```bash
bash scripts/install_lgpio.sh
bash scripts/fix_pip.sh
```

### Сервы не двигаются (программа не падает)
```bash
bash scripts/diagnose_servo.sh
```
Самые частые причины:
1. Нет общей земли между БП серв и Pi.
2. Сигнал не к GPIO 12/13, а к другому пину.
3. Пользователь не в группе gpio: `sudo usermod -aG gpio $USER`.

Даже если драйвер не поднимется — система переключается на dummy,
сайт работает, можно отлаживать остальное.

### Серва крутится не в ту сторону
В `sirius_tracker/servo/controller.py` поменяйте знак Kp на отрицательный.
Либо разверните серву физически в кронштейне.

### Серва уезжает в крайний угол и стоит
Подберите импульсы под конкретную серву в `config/default.yaml`:
```yaml
servo:
  min_pulse_ms: 1.0      # стандарт 0.5
  max_pulse_ms: 2.0      # стандарт 2.5
```

### `picamera2 не установлена` в venv (на Trixie)
```bash
source .venv/bin/activate
bash scripts/install_picamera2_venv.sh
```
Если не помогло — переключитесь на rpicam-бэкенд:
```yaml
camera:
  backend: rpicam       # вместо picamera2
```

### `error querying device` от голоса
Микрофона нет — система сама отключит голос с одним WARNING.
Делать ничего не надо.

### Дашборд бесконечно грузится
```bash
pip uninstall -y eventlet
pip install simple-websocket
```
Текущий код уже использует threading-режим Werkzeug, без eventlet.

### Камера не отдаёт кадры
```bash
rpicam-vid --list-cameras           # должна быть видна
python scripts/test_camera.py        # проверка из Python
# Если picamera2 не работает в venv:
# config/default.yaml → camera.backend: rpicam
```

### Что-то ещё
```bash
bash scripts/fix_pip.sh
```

## 6. Конфигурация под ваше железо

Всё — в `config/default.yaml`.

### Другие пины GPIO для серв
```yaml
servo:
  pan_gpio: 18         # любой из 12, 13, 18, 19
  tilt_gpio: 19
```

### USB-веб-камера вместо CSI
```yaml
camera:
  backend: opencv
  device: 0
```

### Arduino-мост вместо прямого GPIO
```yaml
servo:
  driver: serial
  serial_port: /dev/ttyUSB0
  serial_baud: 115200
```

### Любой параметр через ENV
```bash
SIRIUS_SERVO_DRIVER=dummy \
SIRIUS_CAMERA_BACKEND=opencv \
SIRIUS_VOICE_ENABLED=false \
python -m sirius_tracker
```

## 7. Автозапуск через systemd

```bash
sudo cp systemd/sirius-tracker.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now sirius-tracker
journalctl -u sirius-tracker -f
```

Поправьте `WorkingDirectory` и `ExecStart` в `.service`, если у вас не
`/home/pi/sirius_tracker`.

Группы пользователя: `gpio`, `video`, `audio`. Проверка: `groups $USER`.
Если чего-то нет: `sudo usermod -aG gpio,video,audio $USER` + перелогин.

## 8. Минимальная проверка без железа

```bash
SIRIUS_SERVO_DRIVER=dummy SIRIUS_CAMERA_BACKEND=opencv \
SIRIUS_VOICE_ENABLED=false python -m sirius_tracker
```

Откройте `http://localhost:8080` — увидите дашборд с placeholder
«waiting for camera». Значит веб, оркестратор, жесты-движок и
серв-фолбэк работают.

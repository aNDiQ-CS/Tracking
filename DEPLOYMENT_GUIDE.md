camera:
  backend: picamera2
  device: 0
  width: 640
  height: 480
  fps: 30
  rotation: 0
  hflip: false

servo:
  # Драйвер: gpio (для Pi 5, рекомендуется), serial (Arduino), dummy (отладка).
  driver: gpio
  # GPIO с аппаратным PWM на Pi 5: 12, 13, 18, 19.
  pan_gpio: 12
  tilt_gpio: 13
  # Длительность импульса в мс для крайних углов сервы.
  min_pulse_ms: 0.5
  max_pulse_ms: 2.5
  # Параметры для driver: serial
  serial_port: /dev/ttyUSB0
  serial_baud: 115200
  # Лимиты углов
  pan_min: 10
  pan_max: 170
  pan_center: 90
  tilt_min: 30
  tilt_max: 150
  tilt_center: 90
  # Плавность
  max_step_deg: 3.0
  deadzone: 0.08

tracking:
  confidence: 0.45
  detect_every: 6
  model: yolov8n.pt
  lock: true

gesture:
  enabled: true
  engine: pose
  pose_model: yolov8n-pose.pt
  cooldown: 1.5

voice:
  enabled: true
  model_path: models/vosk-model-small-ru-0.22
  sample_rate: 16000
  wake_word: сириус
  command_window: 4.0

presentation:
  method: keypress
  next_key: right
  prev_key: left

recording:
  output_dir: recordings
  codec: mp4v
  extension: mp4
  max_duration: 3600

web:
  host: 0.0.0.0
  port: 8080
  secret: change-me-in-production
  public_url: auto

logging:
  level: INFO
  file: logs/sirius.log

"""Веб-сервер: Flask с threading-режимом + MJPEG + Socket.IO + QR + REST."""
from __future__ import annotations

import io
import logging
import socket
import time

import cv2
import numpy as np
from flask import Flask, Response, jsonify, render_template, request, send_file
from flask_socketio import SocketIO

from sirius_tracker.core.events import Events, bus

log = logging.getLogger(__name__)


def _local_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


def create_app(orchestrator, cfg) -> tuple[Flask, SocketIO]:
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config["SECRET_KEY"] = cfg.web.secret

    # async_mode=threading — Werkzeug с потоками. eventlet на Python 3.11+
    # даёт зависания HTTP, gevent на aarch64 капризен.
    socketio = SocketIO(app, async_mode="threading", cors_allowed_origins="*")

    # Шина → Socket.IO
    def bridge(event_name: str):
        def _h(data):
            try:
                socketio.emit(event_name, data)
            except Exception:
                pass
        return _h

    for ev in (Events.PERSON_DETECTED, Events.PERSON_LOST, Events.TRACKING_STATE,
               Events.SERVO_MOVED, Events.GESTURE, Events.VOICE_COMMAND,
               Events.RECORDING_STARTED, Events.RECORDING_STOPPED,
               Events.SLIDE_CHANGED, Events.SYSTEM_STATS, Events.ERROR):
        bus.subscribe(ev, bridge(ev))

    public_url = cfg.web.public_url
    if public_url == "auto":
        public_url = f"http://{_local_ip()}:{cfg.web.port}"

    @app.route("/")
    def index():
        return render_template("index.html", public_url=public_url)

    @app.route("/dashboard")
    def dashboard():
        return render_template("dashboard.html")

    @app.route("/remote")
    def remote():
        return render_template("remote.html")

    @app.route("/qr")
    def qr_png():
        import qrcode
        img = qrcode.make(f"{public_url}/remote")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        return send_file(buf, mimetype="image/png")

    @app.route("/video_feed")
    def video_feed():
        return Response(
            _mjpeg_generator(orchestrator),
            mimetype="multipart/x-mixed-replace; boundary=frame",
        )

    @app.route("/api/state")
    def api_state():
        return jsonify(orchestrator.system_state())

    @app.route("/api/servo/center", methods=["POST"])
    def api_center():
        orchestrator.servos.center()
        return jsonify({"ok": True})

    @app.route("/api/servo/nudge", methods=["POST"])
    def api_nudge():
        data = request.get_json(silent=True) or {}
        d_pan = float(data.get("pan", 0))
        d_tilt = float(data.get("tilt", 0))
        orchestrator.servos.nudge(d_pan, d_tilt)
        return jsonify({"ok": True})

    @app.route("/api/tracking/pause", methods=["POST"])
    def api_pause():
        orchestrator.tracking_paused = True
        return jsonify({"ok": True})

    @app.route("/api/tracking/resume", methods=["POST"])
    def api_resume():
        orchestrator.tracking_paused = False
        return jsonify({"ok": True})

    @app.route("/api/record/start", methods=["POST"])
    def api_rec_start():
        orchestrator.recorder.start()
        return jsonify({"ok": True})

    @app.route("/api/record/stop", methods=["POST"])
    def api_rec_stop():
        orchestrator.recorder.stop()
        return jsonify({"ok": True})

    @app.route("/api/slide/next", methods=["POST"])
    def api_slide_next():
        orchestrator.slides.next()
        return jsonify({"ok": True})

    @app.route("/api/slide/prev", methods=["POST"])
    def api_slide_prev():
        orchestrator.slides.prev()
        return jsonify({"ok": True})

    @app.route("/api/slide/reset", methods=["POST"])
    def api_slide_reset():
        orchestrator.slides.reset()
        return jsonify({"ok": True})

    @app.route("/api/slide/total", methods=["POST"])
    def api_slide_total():
        data = request.get_json(silent=True) or {}
        orchestrator.slides.set_total(int(data.get("total", 0)))
        return jsonify({"ok": True})

    return app, socketio


def _mjpeg_generator(orchestrator):
    """MJPEG-стрим. Если кадров ещё нет — отдаём placeholder."""
    boundary = b"--frame"
    placeholder = np.zeros((240, 320, 3), dtype=np.uint8)
    cv2.putText(placeholder, "waiting for camera", (18, 130),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (230, 230, 230), 1, cv2.LINE_AA)
    while True:
        frame = orchestrator.get_annotated_frame()
        if frame is None:
            frame = placeholder
        ok, jpg = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        if not ok:
            time.sleep(0.1)
            continue
        data = jpg.tobytes()
        chunk = (
            boundary + b"\r\n"
            b"Content-Type: image/jpeg\r\n"
            b"Content-Length: " + str(len(data)).encode() + b"\r\n\r\n"
            + data + b"\r\n"
        )
        try:
            yield chunk
        except GeneratorExit:
            return
        time.sleep(0.05)

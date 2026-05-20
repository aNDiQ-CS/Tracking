{% extends "base.html" %}
{% block title %}Sirius Tracker · Дашборд{% endblock %}
{% block body_class %}is-dashboard{% endblock %}

{% block content %}
<section class="dash">
  <div class="dash__video">
    <div class="video-wrap">
      <img src="/video_feed" alt="Live feed" class="video-wrap__img" />
      <div class="hud">
        <div class="hud__row">
          <span class="hud__dot hud__dot--live"></span>
          <span class="hud__label">LIVE</span>
          <span class="hud__metric" id="fps-badge">— fps</span>
        </div>
        <div class="hud__row hud__row--end">
          <span class="hud__metric" id="pan-badge">pan —</span>
          <span class="hud__metric" id="tilt-badge">tilt —</span>
        </div>
      </div>
    </div>
    <div class="controls">
      <div class="pad">
        <button class="pad__btn pad__btn--up" data-nudge="0,-5">▲</button>
        <button class="pad__btn pad__btn--down" data-nudge="0,5">▼</button>
        <button class="pad__btn pad__btn--left" data-nudge="-5,0">◀</button>
        <button class="pad__btn pad__btn--right" data-nudge="5,0">▶</button>
        <button class="pad__btn pad__btn--center" id="btn-center">⌘</button>
      </div>
      <div class="controls__group">
        <button class="btn" id="btn-pause">Пауза</button>
        <button class="btn" id="btn-resume">Следить</button>
      </div>
      <div class="controls__group">
        <button class="btn btn--rec" id="btn-rec">● Запись</button>
      </div>
      <div class="controls__group controls__group--slides">
        <button class="btn" id="btn-prev">← Слайд</button>
        <span class="slide-counter"><span id="slide-cur">1</span>/<span id="slide-total">—</span></span>
        <button class="btn" id="btn-next">Слайд →</button>
      </div>
    </div>
  </div>

  <aside class="dash__side">
    <div class="panel">
      <h3 class="panel__title">Статус</h3>
      <dl class="status">
        <dt>Трекинг</dt><dd id="stat-tracking">—</dd>
        <dt>Запись</dt><dd id="stat-record">—</dd>
        <dt>Последний жест</dt><dd id="stat-gesture">—</dd>
        <dt>Последняя команда</dt><dd id="stat-voice">—</dd>
      </dl>
    </div>
    <div class="panel panel--log">
      <h3 class="panel__title">События</h3>
      <ul id="log" class="log"></ul>
    </div>
  </aside>
</section>
{% endblock %}

{% block scripts %}
<script src="/socket.io/socket.io.js"></script>
<script src="{{ url_for('static', filename='js/dashboard.js') }}"></script>
{% endblock %}

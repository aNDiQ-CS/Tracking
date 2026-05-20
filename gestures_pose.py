{% extends "base.html" %}
{% block title %}Пульт · Sirius Tracker{% endblock %}
{% block body_class %}is-remote{% endblock %}

{% block content %}
<section class="remote">
  <div class="remote__group">
    <h3 class="remote__h">Камера</h3>
    <div class="remote__grid">
      <button class="rbtn rbtn--big" data-nudge="0,-8">▲</button>
      <button class="rbtn rbtn--big" data-nudge="-8,0">◀</button>
      <button class="rbtn rbtn--big rbtn--accent" id="rbtn-center">⌘</button>
      <button class="rbtn rbtn--big" data-nudge="8,0">▶</button>
      <button class="rbtn rbtn--big" data-nudge="0,8">▼</button>
    </div>
    <div class="remote__row">
      <button class="rbtn rbtn--wide" id="rbtn-pause">Пауза</button>
      <button class="rbtn rbtn--wide" id="rbtn-resume">Следить</button>
    </div>
  </div>

  <div class="remote__group">
    <h3 class="remote__h">Презентация</h3>
    <div class="remote__row">
      <button class="rbtn rbtn--wide" id="rbtn-prev">← Назад</button>
      <button class="rbtn rbtn--wide" id="rbtn-next">Вперёд →</button>
    </div>
  </div>

  <div class="remote__group">
    <h3 class="remote__h">Запись</h3>
    <button class="rbtn rbtn--rec" id="rbtn-rec">● Старт / Стоп</button>
  </div>
</section>
{% endblock %}

{% block scripts %}
<script src="{{ url_for('static', filename='js/remote.js') }}"></script>
{% endblock %}

{% extends "base.html" %}
{% block title %}Sirius Tracker · старт{% endblock %}
{% block body_class %}is-landing{% endblock %}

{% block content %}
<section class="landing">
  <div class="landing__intro">
    <h1 class="landing__title">
      Камера,<br/>
      которая<br/>
      <span class="landing__accent">видит вас.</span>
    </h1>
    <p class="landing__lead">
      Система автономно следит за выступающим на Raspberry Pi 5.
      Жест — листает слайды, голос — запускает запись,
      серва — держит вас в кадре.
    </p>
    <div class="landing__cta">
      <a class="btn btn--primary" href="/dashboard">Открыть дашборд →</a>
      <a class="btn btn--ghost" href="/remote">Мобильный пульт</a>
    </div>
  </div>
  <aside class="landing__qr">
    <div class="qr-card">
      <img src="/qr" alt="QR для мобильного пульта" />
      <p class="qr-card__hint">Отсканируйте телефоном,<br/>чтобы получить пульт</p>
      <code class="qr-card__url">{{ public_url }}/remote</code>
    </div>
  </aside>
</section>
{% endblock %}

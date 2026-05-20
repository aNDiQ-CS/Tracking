<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1" />
  <title>{% block title %}Sirius Tracker{% endblock %}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" crossorigin />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  {# Шрифты грузим асинхронно: страница покажется даже без интернета. #}
  <link rel="stylesheet"
        href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Manrope:wght@300;500;700;800&display=swap"
        media="print" onload="this.media='all'" />
  <link rel="stylesheet" href="{{ url_for('static', filename='css/app.css') }}" />
</head>
<body class="{% block body_class %}{% endblock %}">
  <header class="top">
    <a href="/" class="brand">
      <span class="brand__dot"></span>
      <span class="brand__name">SIRIUS<span class="brand__slash">/</span>TRACKER</span>
    </a>
    <nav class="top__nav">
      <a href="/dashboard">Дашборд</a>
      <a href="/remote">Пульт</a>
    </nav>
  </header>
  <main>
    {% block content %}{% endblock %}
  </main>
  {% block scripts %}{% endblock %}
</body>
</html>

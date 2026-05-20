/* ===========================================================================
   SIRIUS TRACKER · UI
   ========================================================================== */

:root {
  --bg: #0a0d10;
  --bg-elev: #12171c;
  --bg-panel: #171d23;
  --fg: #e9eef3;
  --fg-dim: #8a96a3;
  --fg-faint: #4c5865;
  --accent: #00ff88;
  --accent-dim: #00b25f;
  --warn: #ffb020;
  --danger: #ff3b5c;
  --border: #232a31;

  --font-display: 'Manrope', system-ui, sans-serif;
  --font-mono: 'JetBrains Mono', ui-monospace, monospace;

  --r-sm: 6px;
  --r-md: 10px;
  --r-lg: 16px;
}

* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }

body {
  background:
    radial-gradient(circle at 20% -10%, rgba(0, 255, 136, 0.06), transparent 40%),
    radial-gradient(circle at 110% 10%, rgba(0, 255, 136, 0.04), transparent 50%),
    var(--bg);
  color: var(--fg);
  font-family: var(--font-display);
  font-weight: 300;
  min-height: 100vh;
  letter-spacing: 0.01em;
}

/* --------------------------- header ---------------------------- */
.top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 18px 28px;
  border-bottom: 1px solid var(--border);
  background: rgba(10, 13, 16, 0.7);
  backdrop-filter: blur(8px);
  position: sticky;
  top: 0;
  z-index: 10;
}
.brand {
  color: var(--fg);
  text-decoration: none;
  display: flex;
  align-items: center;
  gap: 10px;
  font-family: var(--font-mono);
  font-weight: 600;
  font-size: 13px;
  letter-spacing: 0.08em;
}
.brand__dot {
  width: 10px; height: 10px; border-radius: 50%;
  background: var(--accent);
  box-shadow: 0 0 8px var(--accent);
  animation: pulse 2s ease-in-out infinite;
}
.brand__slash { color: var(--accent); margin: 0 2px; }

@keyframes pulse {
  0%, 100% { opacity: 1; box-shadow: 0 0 8px var(--accent); }
  50% { opacity: 0.45; box-shadow: 0 0 2px var(--accent); }
}

.top__nav { display: flex; gap: 20px; }
.top__nav a {
  color: var(--fg-dim);
  text-decoration: none;
  font-size: 14px;
  font-family: var(--font-mono);
  padding: 6px 10px;
  border-radius: var(--r-sm);
  transition: color 0.15s, background 0.15s;
}
.top__nav a:hover { color: var(--fg); background: var(--bg-elev); }

main { padding: 32px 28px; max-width: 1400px; margin: 0 auto; }

/* --------------------------- landing --------------------------- */
.landing {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 48px;
  align-items: center;
  min-height: 70vh;
}
.landing__title {
  font-size: clamp(48px, 7vw, 96px);
  font-weight: 800;
  line-height: 0.96;
  margin: 0 0 24px;
  letter-spacing: -0.03em;
}
.landing__accent {
  color: var(--accent);
  position: relative;
  display: inline-block;
}
.landing__accent::after {
  content: '';
  position: absolute;
  left: 0; right: 0; bottom: 4px;
  height: 10px; background: var(--accent); opacity: 0.15;
  z-index: -1;
}
.landing__lead {
  color: var(--fg-dim);
  font-size: 18px;
  max-width: 46ch;
  line-height: 1.5;
}
.landing__cta { display: flex; gap: 12px; margin-top: 28px; flex-wrap: wrap; }

.qr-card {
  background: var(--bg-panel);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 20px;
  text-align: center;
  max-width: 320px;
  margin-left: auto;
}
.qr-card img {
  width: 100%;
  background: #fff;
  padding: 12px;
  border-radius: var(--r-md);
  display: block;
}
.qr-card__hint {
  color: var(--fg-dim);
  font-size: 13px;
  margin: 12px 0 6px;
  line-height: 1.4;
}
.qr-card__url {
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--accent);
  word-break: break-all;
}

/* --------------------------- buttons --------------------------- */
.btn {
  background: var(--bg-elev);
  color: var(--fg);
  border: 1px solid var(--border);
  padding: 10px 18px;
  font-family: var(--font-mono);
  font-size: 13px;
  border-radius: var(--r-md);
  cursor: pointer;
  transition: border-color 0.15s, background 0.15s, transform 0.05s;
  text-decoration: none;
  display: inline-flex; align-items: center; gap: 6px;
}
.btn:hover { border-color: var(--accent); }
.btn:active { transform: translateY(1px); }
.btn--primary {
  background: var(--accent);
  color: #001f10;
  border-color: var(--accent);
  font-weight: 600;
}
.btn--primary:hover { background: #0cff92; }
.btn--ghost { background: transparent; }
.btn--rec { color: var(--danger); border-color: rgba(255, 59, 92, 0.4); }
.btn--rec:hover { border-color: var(--danger); }
.btn--rec.is-active {
  background: var(--danger); color: #fff; border-color: var(--danger);
}

/* --------------------------- dashboard ------------------------- */
.dash {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 360px;
  gap: 24px;
}
@media (max-width: 900px) { .dash { grid-template-columns: 1fr; } }

.video-wrap {
  position: relative;
  background: #000;
  border-radius: var(--r-lg);
  overflow: hidden;
  border: 1px solid var(--border);
  aspect-ratio: 4 / 3;
}
.video-wrap__img { width: 100%; height: 100%; object-fit: contain; display: block; }

.hud {
  position: absolute;
  inset: 14px;
  pointer-events: none;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.hud__row {
  display: flex; align-items: center; gap: 10px;
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--fg);
  text-shadow: 0 1px 2px rgba(0,0,0,0.8);
}
.hud__row--end { justify-content: flex-end; }
.hud__label { letter-spacing: 0.15em; font-weight: 600; }
.hud__metric {
  background: rgba(0,0,0,0.4);
  padding: 3px 8px;
  border-radius: var(--r-sm);
  border: 1px solid rgba(255,255,255,0.08);
}
.hud__dot {
  width: 10px; height: 10px; border-radius: 50%;
}
.hud__dot--live {
  background: var(--accent);
  box-shadow: 0 0 8px var(--accent);
  animation: pulse 1.6s infinite;
}

.controls {
  margin-top: 16px;
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  align-items: center;
  padding: 14px;
  background: var(--bg-panel);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
}
.controls__group { display: flex; gap: 8px; align-items: center; }
.controls__group--slides { margin-left: auto; }
.slide-counter {
  font-family: var(--font-mono);
  color: var(--fg-dim);
  font-size: 13px;
  min-width: 50px;
  text-align: center;
}

/* D-pad */
.pad {
  display: grid;
  grid-template-columns: repeat(3, 36px);
  grid-template-rows: repeat(3, 36px);
  gap: 2px;
}
.pad__btn {
  background: var(--bg-elev);
  color: var(--fg);
  border: 1px solid var(--border);
  font-family: var(--font-mono);
  cursor: pointer;
  border-radius: var(--r-sm);
  transition: border-color 0.1s, background 0.1s;
}
.pad__btn:hover { border-color: var(--accent); color: var(--accent); }
.pad__btn--up { grid-column: 2; grid-row: 1; }
.pad__btn--left { grid-column: 1; grid-row: 2; }
.pad__btn--center { grid-column: 2; grid-row: 2; color: var(--accent); }
.pad__btn--right { grid-column: 3; grid-row: 2; }
.pad__btn--down { grid-column: 2; grid-row: 3; }

/* Sidebar */
.dash__side { display: flex; flex-direction: column; gap: 16px; }
.panel {
  background: var(--bg-panel);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 16px;
}
.panel__title {
  font-family: var(--font-mono);
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.15em;
  color: var(--fg-dim);
  margin: 0 0 12px;
  font-weight: 600;
}
.status {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4px 12px;
  margin: 0;
  font-family: var(--font-mono);
  font-size: 13px;
}
.status dt { color: var(--fg-dim); }
.status dd { margin: 0; color: var(--fg); text-align: right; }

.panel--log { flex: 1; display: flex; flex-direction: column; min-height: 300px; }
.log {
  list-style: none;
  padding: 0; margin: 0;
  overflow-y: auto;
  font-family: var(--font-mono);
  font-size: 12px;
  flex: 1;
  max-height: 400px;
}
.log li {
  padding: 4px 0;
  border-bottom: 1px dashed var(--border);
  color: var(--fg-dim);
  display: flex; gap: 10px;
}
.log li:first-child { color: var(--fg); }
.log__ts { color: var(--fg-faint); flex-shrink: 0; }
.log__type {
  color: var(--accent);
  min-width: 14ch;
  flex-shrink: 0;
}
.log__type--voice { color: #6ea8ff; }
.log__type--gesture { color: #ffc048; }
.log__type--rec { color: var(--danger); }

/* --------------------------- remote --------------------------- */
.remote {
  max-width: 420px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 24px;
}
.remote__group {
  background: var(--bg-panel);
  border: 1px solid var(--border);
  border-radius: var(--r-lg);
  padding: 18px;
}
.remote__h {
  font-family: var(--font-mono);
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.2em;
  color: var(--fg-dim);
  margin: 0 0 14px;
}
.remote__grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}
.remote__grid > :nth-child(1) { grid-column: 2; }
.remote__grid > :nth-child(2) { grid-column: 1; grid-row: 2; }
.remote__grid > :nth-child(3) { grid-column: 2; grid-row: 2; }
.remote__grid > :nth-child(4) { grid-column: 3; grid-row: 2; }
.remote__grid > :nth-child(5) { grid-column: 2; grid-row: 3; }

.remote__row { display: flex; gap: 10px; margin-top: 12px; }
.remote__row .rbtn { flex: 1; }

.rbtn {
  background: var(--bg-elev);
  color: var(--fg);
  border: 1px solid var(--border);
  font-family: var(--font-mono);
  font-size: 16px;
  border-radius: var(--r-md);
  cursor: pointer;
  transition: transform 0.05s, border-color 0.15s, background 0.15s;
  touch-action: manipulation;
  user-select: none;
  -webkit-tap-highlight-color: transparent;
}
.rbtn:active { transform: scale(0.95); }
.rbtn--big { aspect-ratio: 1; font-size: 28px; }
.rbtn--wide { padding: 16px; }
.rbtn--accent { color: var(--accent); border-color: var(--accent); }
.rbtn--rec {
  width: 100%;
  padding: 22px;
  color: var(--danger);
  border-color: rgba(255,59,92,0.4);
  font-size: 18px;
}
.rbtn--rec.is-active { background: var(--danger); color: #fff; border-color: var(--danger); }

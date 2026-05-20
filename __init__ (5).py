const socket = io({ transports: ["websocket", "polling"] });
const $ = (id) => document.getElementById(id);

function post(path, body) {
  return fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : null,
  }).catch(e => console.warn("POST failed", path, e));
}

document.querySelectorAll(".pad__btn[data-nudge]").forEach(btn => {
  btn.addEventListener("click", () => {
    const [pan, tilt] = btn.dataset.nudge.split(",").map(Number);
    post("/api/servo/nudge", { pan, tilt });
  });
});
$("btn-center")?.addEventListener("click", () => post("/api/servo/center"));
$("btn-pause")?.addEventListener("click", () => post("/api/tracking/pause"));
$("btn-resume")?.addEventListener("click", () => post("/api/tracking/resume"));
$("btn-prev")?.addEventListener("click", () => post("/api/slide/prev"));
$("btn-next")?.addEventListener("click", () => post("/api/slide/next"));

const btnRec = $("btn-rec");
let recording = false;
btnRec?.addEventListener("click", async () => {
  await post(recording ? "/api/record/stop" : "/api/record/start");
});

function setRecState(on) {
  recording = !!on;
  if (!btnRec) return;
  btnRec.classList.toggle("is-active", recording);
  btnRec.textContent = recording ? "■ Остановить" : "● Запись";
  $("stat-record").textContent = recording ? "идёт" : "не активна";
}

document.addEventListener("keydown", (e) => {
  if (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA") return;
  if (e.key === "ArrowRight") post("/api/slide/next");
  else if (e.key === "ArrowLeft") post("/api/slide/prev");
  else if (e.key.toLowerCase() === "r") btnRec?.click();
  else if (e.key.toLowerCase() === "c") post("/api/servo/center");
  else if (e.key === " ") {
    e.preventDefault();
    post("/api/tracking/" + (document.body.dataset.paused === "1" ? "resume" : "pause"));
  }
});

function addLog(type, msg) {
  const ul = $("log");
  if (!ul) return;
  const li = document.createElement("li");
  const ts = new Date().toLocaleTimeString();
  li.innerHTML = `<span class="log__ts">${ts}</span>
    <span class="log__type log__type--${type.toLowerCase()}">${type}</span>
    <span class="log__msg">${msg}</span>`;
  ul.insertBefore(li, ul.firstChild);
  while (ul.children.length > 50) ul.removeChild(ul.lastChild);
}

socket.on("system.stats", d => {
  if (d.fps !== undefined) $("fps-badge").textContent = `${d.fps.toFixed(1)} fps`;
});
socket.on("servo.moved", d => {
  $("pan-badge").textContent = `pan ${d.pan.toFixed(1)}°`;
  $("tilt-badge").textContent = `tilt ${d.tilt.toFixed(1)}°`;
});
socket.on("tracking.state", d => {
  $("stat-tracking").textContent = "активен";
});
socket.on("tracking.person_lost", () => {
  $("stat-tracking").textContent = "цель потеряна";
});
socket.on("gesture.recognized", d => {
  $("stat-gesture").textContent = `${d.name} (${d.handedness})`;
  addLog("GESTURE", `${d.name} (${d.handedness})`);
});
socket.on("voice.command", d => {
  $("stat-voice").textContent = d.intent;
  addLog("VOICE", `${d.intent} — «${d.text}»`);
});
socket.on("recording.started", d => { setRecState(true); addLog("REC", "запись начата"); });
socket.on("recording.stopped", d => { setRecState(false); addLog("REC", "запись остановлена"); });
socket.on("presentation.slide_changed", d => {
  $("slide-cur").textContent = d.slide;
  if (d.total) $("slide-total").textContent = d.total;
});
socket.on("connect", () => addLog("SYSTEM", "подключено"));
socket.on("disconnect", () => addLog("SYSTEM", "отключено"));

// Подтягиваем начальное состояние
fetch("/api/state").then(r => r.json()).then(st => {
  if (st.fps !== undefined) $("fps-badge").textContent = `${st.fps.toFixed(1)} fps`;
  $("pan-badge").textContent = `pan ${st.pan?.toFixed(1) ?? "—"}°`;
  $("tilt-badge").textContent = `tilt ${st.tilt?.toFixed(1) ?? "—"}°`;
  setRecState(st.recording);
  if (st.slide) $("slide-cur").textContent = st.slide;
  if (st.slides_total) $("slide-total").textContent = st.slides_total;
}).catch(() => {});

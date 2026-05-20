const $ = (id) => document.getElementById(id);

function post(path, body) {
  navigator.vibrate?.(30);
  return fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : null,
  }).catch(e => console.warn("POST failed", path, e));
}

document.querySelectorAll(".rbtn[data-nudge]").forEach(btn => {
  btn.addEventListener("click", () => {
    const [pan, tilt] = btn.dataset.nudge.split(",").map(Number);
    post("/api/servo/nudge", { pan, tilt });
  });
});
$("rbtn-center")?.addEventListener("click", () => post("/api/servo/center"));
$("rbtn-pause")?.addEventListener("click", () => post("/api/tracking/pause"));
$("rbtn-resume")?.addEventListener("click", () => post("/api/tracking/resume"));
$("rbtn-prev")?.addEventListener("click", () => post("/api/slide/prev"));
$("rbtn-next")?.addEventListener("click", () => post("/api/slide/next"));

const btnRec = $("rbtn-rec");
let recording = false;
btnRec?.addEventListener("click", async () => {
  await post(recording ? "/api/record/stop" : "/api/record/start");
});

async function poll() {
  try {
    const r = await fetch("/api/state");
    const st = await r.json();
    recording = !!st.recording;
    btnRec?.classList.toggle("is-active", recording);
  } catch {}
  setTimeout(poll, 2000);
}
poll();

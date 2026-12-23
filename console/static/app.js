"use strict";
const $ = (id) => document.getElementById(id);
let state = { episodes: [], requests: [], stages: [], short_stages: [] };
let fromFor = null;
let selected = null;
let jobId = null;
let logOffset = 0;
let poll = null;
const messages = [];
let lastBrief = null;

async function api(path, body) {
  const res = await fetch(path, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {});
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || res.statusText);
  return data;
}

function when(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  return isNaN(d) ? iso : d.toLocaleString("el-GR", { dateStyle: "short", timeStyle: "short" });
}

function li(text, tag, on, click) {
  const el = document.createElement("li");
  if (on) el.className = "on";
  const a = document.createElement("span");
  a.textContent = text;
  const b = document.createElement("span");
  b.className = "tag";
  b.textContent = tag;
  el.append(a, b);
  if (click) el.addEventListener("click", click);
  return el;
}

function render() {
  const ul = $("episodes");
  ul.replaceChildren(...state.episodes.map((e) =>
    li(e.name, e.kind === "short" ? "short" : "long", e.name === selected, () => { selected = e.name; render(); })));
  $("requests").replaceChildren(...state.requests.map((r) =>
    li(r.title, r.kind === "short" ? "φτιάξε draft" : "long", false,
      r.kind === "short" ? () => runRequest(r) : null)));
  if (!state.requests.length) $("requests").append(li("Κανένα ακόμα", "", false, null));

  const ep = state.episodes.find((e) => e.name === selected);
  $("epTitle").textContent = ep ? ep.name : "Διάλεξε επεισόδιο";
  $("controls").hidden = !ep || !ep.runnable;
  $("stages").replaceChildren(...(ep ? ep.stages : []).map((s) => {
    const row = document.createElement("li");
    if (s.finished) row.className = "done";
    const dot = document.createElement("span");
    dot.className = "dot";
    const name = document.createElement("span");
    name.textContent = s.id;
    const t = document.createElement("span");
    t.className = "when";
    t.textContent = s.finished ? when(s.finished) : "δεν έχει τρέξει";
    row.append(dot, name, t);
    return row;
  }));
  if (ep && !ep.runnable) $("jobLabel").textContent = "Αυτός ο φάκελος δεν έχει script/ ή make-episode.json, άρα δεν τρέχει από εδώ.";
  const short = Boolean(ep && ep.builder === "short");
  if (fromFor !== selected) {
    fromFor = selected;
    $("from").replaceChildren(new Option("(αυτόματα)", ""),
      ...(short ? state.short_stages : state.stages).map((s) => new Option(s, s)));
    if (short && ep.lang) $("lang").value = ep.lang;
  }
  $("finalBox").hidden = !short;
  $("forceBox").hidden = short;
  const busy = state.job && state.job.running;
  $("run").disabled = $("dry").disabled = busy;
  $("stop").hidden = !busy;
}

async function refresh() {
  state = await api("/api/state");
  if (!selected && state.episodes.length) selected = state.episodes[0].name;
  render();
}

function startJob(dry) {
  const opts = { episode: selected, dry_run: dry, force: $("force").checked, lang: $("lang").value,
    final: !$("finalBox").hidden && $("final").checked };
  if ($("from").value) opts.from = $("from").value;
  return launch(opts, selected + (dry ? " (dry run)" : ""));
}

function runRequest(r) {
  return launch({ request: r.id }, r.title);
}

async function launch(opts, label) {
  try {
    const { id } = await api("/api/jobs", opts);
    jobId = id;
    logOffset = 0;
    $("log").textContent = "";
    $("jobLabel").textContent = "Τρέχει: " + label;
    clearInterval(poll);
    poll = setInterval(tail, 1500);
  } catch (e) {
    $("jobLabel").textContent = e.message === "Τρέχει ήδη άλλη δουλειά" ? "Τρέχει ήδη άλλη δουλειά. Ένα κάθε φορά." : e.message;
  }
  refresh();
}

async function tail() {
  if (!jobId) return;
  const d = await api("/api/jobs/" + jobId + "?offset=" + logOffset);
  logOffset = d.offset;
  const log = $("log");
  log.textContent += d.text;
  log.scrollTop = log.scrollHeight;
  if (!d.running) {
    clearInterval(poll);
    $("jobLabel").textContent = d.exit === 0 ? "Τελείωσε." : "Σταμάτησε με κωδικό " + d.exit + ". Δες το log.";
    refresh();
  }
}

async function refreshAi() {
  const { backends } = await api("/api/ai");
  const box = $("ai");
  box.replaceChildren(...backends.map((b) => {
    const s = document.createElement("span");
    s.className = b.up ? "up" : "down";
    s.textContent = b.name + (b.up ? " ✓ " : " ✗ ");
    return s;
  }));
  const up = backends.some((b) => b.up);
  $("chatNote").textContent = up ? "" : "Κανένα δωρεάν AI backend δεν απαντά. Ξεκίνα το OmniRoute (localhost:20128) ή το Ollama.";
}

function addMsg(role, text) {
  const div = document.createElement("div");
  div.className = "msg " + role;
  div.textContent = text;
  $("messages").append(div);
}

$("chatForm").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const text = $("chatInput").value.trim();
  if (!text) return;
  $("chatInput").value = "";
  messages.push({ role: "user", content: text });
  addMsg("user", text);
  $("chatNote").textContent = "Σκέφτεται…";
  try {
    const out = await api("/api/chat", { messages });
    messages.push({ role: "assistant", content: out.reply });
    addMsg("assistant", out.reply);
    $("chatNote").textContent = "Backend: " + out.backend;
    lastBrief = out.brief;
    $("briefBox").hidden = !lastBrief;
    if (lastBrief) $("briefText").textContent = JSON.stringify(lastBrief, null, 1);
  } catch (e) {
    $("chatNote").textContent = e.message;
  }
});

$("briefSave").addEventListener("click", async () => {
  try {
    const saved = await api("/api/requests", { topic: lastBrief.topic || lastBrief.title, ...lastBrief });
    $("chatNote").textContent = "Αποθηκεύτηκε: " + saved.id;
    $("briefBox").hidden = true;
    refresh();
  } catch (e) {
    $("chatNote").textContent = e.message;
  }
});

$("reqForm").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const f = new FormData(ev.target);
  try {
    const saved = await api("/api/requests", Object.fromEntries(f.entries()));
    $("reqMsg").textContent = "Αποθηκεύτηκε: " + saved.id;
    ev.target.reset();
    refresh();
  } catch (e) {
    $("reqMsg").textContent = e.message;
  }
});

document.querySelectorAll("nav button").forEach((b) => b.addEventListener("click", () => {
  document.querySelectorAll("nav button").forEach((x) => x.classList.toggle("on", x === b));
  for (const id of ["production", "request", "chat"]) $(id).hidden = id !== b.dataset.tab;
}));
$("run").addEventListener("click", () => startJob(false));
$("dry").addEventListener("click", () => startJob(true));
$("stop").addEventListener("click", () => jobId && api("/api/jobs/" + jobId + "/stop", {}).then(refresh));

refresh();
refreshAi();
setInterval(refresh, 10000);

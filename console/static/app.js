"use strict";
const $ = (id) => document.getElementById(id);

const STAGE_INFO = {
  script: ["Σενάριο", "Ελέγχει ότι το κείμενο στέκει πριν γίνει φωνή."],
  narration: ["Φωνή", "Φτιάχνει την αφήγηση."],
  voice: ["Φωνή", "Αφήγηση και ακριβής χρόνος κάθε λέξης."],
  shots: ["Πλάνα", "Χωρίζει το κείμενο σε πλάνα."],
  captions: ["Υπότιτλοι", "Χρόνος ανά λέξη, υπότιτλοι, κίνηση στόματος."],
  lengths: ["Διάρκειες", "Πόσο κρατά κάθε σκηνή."],
  plan: ["Σχέδιο εικόνας", "Τι φαίνεται σε κάθε σκηνή."],
  ingest: ["Αρχειακό υλικό", "Φέρνει το πραγματικό υλικό που χρειάζεται."],
  render: ["Render", "Φτιάχνει τις σκηνές. Το πιο αργό στάδιο."],
  assemble: ["Montage", "Κοπή, χρώμα, ήχος και υπότιτλοι σε ένα βίντεο."],
  qc: ["Έλεγχος", "Μετρά το τελικό βίντεο."],
};
const KIND_LABEL = { long: "Long-form", short: "Short-form" };
const DEFAULT_LENGTH = { long: "480", short: "45" };
const FIELD_LABEL = { kind: "Είδος", title: "Τίτλος", topic: "Θέμα", hook: "Hook", language: "Γλώσσα", length_s: "Διάρκεια (δευτ.)", notes: "Σημειώσεις" };

let state = { episodes: [], requests: [], stages: [], short_stages: [], job: null };
let optionsFor = null;
let selected = null;
let jobId = null;
let logOffset = 0;
let poll = null;
let lastBrief = null;
const messages = [];

async function api(path, body) {
  const res = await fetch(path, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {});
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || res.statusText);
  return data;
}

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

function bold(text) {
  return el("b", "", text);
}

function when(iso) {
  const d = new Date(iso);
  return isNaN(d) ? "" : d.toLocaleString("el-GR", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
}

function tracked(ep) {
  return ep.stages.some((s) => s.finished);
}

function progress(ep) {
  const done = ep.stages.filter((s) => s.finished).length;
  const next = ep.stages.find((s) => !s.finished);
  return { done, total: ep.stages.length, next: next ? next.id : null };
}

function renderSummary() {
  const sum = $("summary");
  sum.replaceChildren();
  if (state.job && state.job.running) {
    sum.append("Τρέχει τώρα: ", bold(state.job.label), ".");
    return;
  }
  const ep = state.episodes.find(tracked);
  if (!ep) {
    sum.textContent = "Κανένα βίντεο δεν έχει ξεκινήσει παραγωγή από εδώ. Ξεκίνα από μια ιδέα.";
    return;
  }
  const p = progress(ep);
  sum.append("Τίποτα δεν τρέχει. Το πιο πρόσφατο βίντεο, ", bold(ep.name), p.next
    ? `, έχει έτοιμα ${p.done} από ${p.total} στάδια. Επόμενο: ${STAGE_INFO[p.next][0]}.`
    : ", έχει ολοκληρώσει όλα τα στάδια.");
}

function episodeButton(e) {
  const p = progress(e);
  const li = el("li");
  const b = el("button", "ep");
  b.type = "button";
  b.setAttribute("aria-pressed", String(e.name === selected));
  const row = el("span", "row");
  row.append(el("span", "name", e.name), el("span", "chip", KIND_LABEL[e.kind]));
  const sub = !e.runnable ? "Μόνο προβολή"
    : !tracked(e) ? "Δεν έχει ξεκινήσει"
    : p.next ? `${p.done} από ${p.total} · επόμενο: ${STAGE_INFO[p.next][0]}` : "Ολοκληρώθηκε";
  b.append(row);
  if (tracked(e)) {
    const bar = el("span", "bar");
    const fill = el("i");
    fill.style.width = (p.done / p.total) * 100 + "%";
    bar.append(fill);
    b.append(bar);
  }
  b.append(el("span", "sub", sub));
  b.addEventListener("click", () => {
    selected = e.name;
    render();
    if (window.innerWidth < 860) $("epBox").scrollIntoView({ behavior: "smooth" });
  });
  li.append(b);
  return li;
}

function renderEpisodes() {
  const active = state.episodes.filter(tracked);
  const rest = state.episodes.filter((e) => !tracked(e));
  const ul = $("episodes");
  ul.replaceChildren(...active.map(episodeButton));
  if (!active.length) ul.append(el("li", "muted", "Κανένα ακόμα."));
  $("olderBox").hidden = !rest.length;
  $("olderSummary").textContent = `Παλιότερα και δοκιμές (${rest.length})`;
  $("older").replaceChildren(...rest.map(episodeButton));
}

function renderRequests() {
  for (const id of ["requests", "requests2"]) {
    const ul = $(id);
    ul.replaceChildren(...state.requests.map((r) => {
      const li = el("li");
      li.append(el("span", "t", r.title), el("span", "m", `${KIND_LABEL[r.kind]} · ${when(r.created)}`));
      if (r.kind === "short") {
        const b = el("button", "", "Φτιάξε draft");
        b.type = "button";
        b.disabled = !!(state.job && state.job.running);
        b.addEventListener("click", () => { showTab("production"); launch({ request: r.id }, "Φτιάχνεται το draft…"); });
        li.append(b);
      }
      return li;
    }));
    if (!state.requests.length) ul.append(el("li", "muted", "Καμία ακόμα. Φτιάξε μία από το «Νέο βίντεο» ή με τον βοηθό."));
  }
}

function renderDetail() {
  const ep = state.episodes.find((e) => e.name === selected);
  $("empty").hidden = !!ep;
  $("epBox").hidden = !ep;
  if (!ep) return;
  const p = progress(ep);
  $("epTitle").textContent = ep.name;
  $("epKind").textContent = KIND_LABEL[ep.kind];
  $("epNext").replaceChildren(...(ep.runnable
    ? (p.next ? ["Επόμενο βήμα: ", bold(STAGE_INFO[p.next][0]), "."] : ["Όλα τα στάδια έχουν τρέξει."])
    : ["Αυτός ο φάκελος δεν έχει σενάριο ή ιστορικό παραγωγής, οπότε εδώ τον βλέπεις μόνο."]));
  $("stages").replaceChildren(...ep.stages.map((s) => {
    const [name, what] = STAGE_INFO[s.id];
    const isNext = ep.runnable && s.id === p.next;
    const li = el("li", s.finished ? "done" : isNext ? "next-step" : "");
    li.append(el("span", "mark", s.finished ? "✓" : isNext ? "→" : "·"), el("span", "name", name),
      el("span", "state", s.finished ? when(s.finished) : isNext ? "επόμενο" : "περιμένει"), el("span", "what", what));
    return li;
  }));
  $("controls").hidden = !ep.runnable;
  $("run").textContent = p.next ? "Συνέχισε την παραγωγή" : "Ξανατρέξε";
  const busy = !!(state.job && state.job.running);
  $("run").disabled = $("dry").disabled = busy;
  $("stop").hidden = !busy;
}

function render() {
  renderSummary();
  renderEpisodes();
  renderRequests();
  renderDetail();
  const ep = state.episodes.find((e) => e.name === selected);
  const short = !!ep && ep.builder === "short";
  if (optionsFor !== selected) {
    optionsFor = selected;
    $("from").replaceChildren(new Option("Από το επόμενο που λείπει", ""),
      ...(short ? state.short_stages : state.stages).map((s) => new Option(STAGE_INFO[s][0], s)));
    $("final").checked = false;
    if (short && ep.lang) $("lang").value = ep.lang;
  }
  $("finalBox").hidden = !short;
  $("forceBox").hidden = short;
}

async function refresh() {
  state = await api("/api/state");
  if (!selected) {
    const first = state.episodes.find(tracked) || state.episodes[0];
    selected = first ? first.name : null;
  }
  render();
}

function startJob(dry) {
  const opts = { episode: selected, dry_run: dry, force: $("force").checked, lang: $("lang").value, final: $("final").checked };
  if ($("from").value) opts.from = $("from").value;
  return launch(opts, dry ? "Τι θα τρέξει" : "Τρέχει…");
}

async function launch(opts, label) {
  $("logBox").hidden = false;
  try {
    const { id } = await api("/api/jobs", opts);
    jobId = id;
    logOffset = 0;
    $("log").textContent = "";
    $("jobLabel").textContent = label;
    clearInterval(poll);
    poll = setInterval(tail, 1500);
  } catch (e) {
    $("jobLabel").textContent = e.message;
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
    $("jobLabel").textContent = d.exit === 0 ? "Τελείωσε" : "Σταμάτησε με σφάλμα (κωδικός " + d.exit + ")";
    refresh();
  }
}

async function refreshAi() {
  const { backends } = await api("/api/ai");
  const live = backends.find((b) => b.up);
  const box = $("ai");
  box.replaceChildren();
  if (live) box.append("AI: ", bold(live.name));
  else box.textContent = "AI: δεν βρέθηκε";
  $("chatNote").textContent = live ? "" : "Δεν απαντά κανένα δωρεάν AI. Άνοιξε το OmniRoute (localhost:20128) ή το Ollama και ξαναδοκίμασε.";
}

function showTab(name) {
  document.querySelectorAll("nav button").forEach((b) =>
    b.dataset.tab === name ? b.setAttribute("aria-current", "page") : b.removeAttribute("aria-current"));
  for (const id of ["production", "request", "chat"]) $(id).hidden = id !== name;
}

function setKind(kind) {
  document.querySelector(`#reqForm input[name=kind][value=${kind}]`).checked = true;
  $("lengthInput").placeholder = DEFAULT_LENGTH[kind] + " (προεπιλογή)";
}

function addMsg(role, text) {
  $("messages").append(el("div", "msg " + role, text));
}

async function send(text) {
  messages.push({ role: "user", content: text });
  addMsg("user", text);
  $("chatNote").textContent = "Σκέφτεται…";
  try {
    const out = await api("/api/chat", { messages });
    messages.push({ role: "assistant", content: out.reply });
    addMsg("assistant", out.reply);
    $("chatNote").textContent = "Απάντησε το " + out.backend;
    lastBrief = out.brief;
    $("briefBox").hidden = !lastBrief;
    if (lastBrief) {
      $("briefList").replaceChildren(...Object.entries(lastBrief).filter(([, v]) => v !== "" && v != null).flatMap(([k, v]) =>
        [el("dt", "", FIELD_LABEL[k] || k), el("dd", "", k === "kind" ? KIND_LABEL[v] || v : String(v))]));
    }
  } catch (e) {
    $("chatNote").textContent = e.message;
  }
}

$("chatForm").addEventListener("submit", (ev) => {
  ev.preventDefault();
  const text = $("chatInput").value.trim();
  if (!text) return;
  $("chatInput").value = "";
  send(text);
});
$("chips").addEventListener("click", (ev) => { if (ev.target.tagName === "BUTTON") send(ev.target.textContent); });

$("briefSave").addEventListener("click", async () => {
  try {
    const saved = await api("/api/requests", { topic: lastBrief.topic || lastBrief.title, ...lastBrief });
    $("chatNote").textContent = "Αποθηκεύτηκε: " + saved.title;
    $("briefBox").hidden = true;
    refresh();
  } catch (e) {
    $("chatNote").textContent = e.message;
  }
});

$("reqForm").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const data = Object.fromEntries(new FormData(ev.target).entries());
  try {
    const saved = await api("/api/requests", data);
    $("reqMsg").textContent = "Αποθηκεύτηκε: " + saved.title;
    ev.target.reset();
    setKind(data.kind);
    refresh();
  } catch (e) {
    $("reqMsg").textContent = e.message;
  }
});
document.querySelectorAll("#reqForm input[name=kind]").forEach((r) => r.addEventListener("change", () => setKind(r.value)));

document.querySelectorAll("nav button").forEach((b) => b.addEventListener("click", () => showTab(b.dataset.tab)));
document.querySelectorAll("[data-new]").forEach((b) => b.addEventListener("click", () => { setKind(b.dataset.new); showTab("request"); }));
$("run").addEventListener("click", () => startJob(false));
$("dry").addEventListener("click", () => startJob(true));
$("stop").addEventListener("click", () => jobId && api("/api/jobs/" + jobId + "/stop", {}).then(refresh));

setKind("long");
refresh();
refreshAi();
setInterval(refresh, 10000);

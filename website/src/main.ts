import "@fontsource-variable/newsreader/opsz.css";
import "@fontsource-variable/red-hat-text";
import "./base.css";
import "./style.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";

type Bench = "ASB" | "WB";
type Stratum = "all" | "S0" | "S1";
interface Cell { id: string; bench: Bench; method: string; backbone: string; backbone_name: string; er_labelled: number; er_audit: number; er_majority: number; abs_error_audit: number; abs_error_majority: number; ir_by_stratum?: Record<Stratum, number> }
interface Gap { gap: number; ci95: [number, number]; holm_sig: number }
interface Split { resamples: number; strata: Record<Stratum, { traces: number; ir_mean_11: Record<string, number>; gaps: Record<string, Gap> }>; contrast: Record<string, { value: number; ci95: [number, number] }> }
interface Step { tau: number; escalated_fraction: number; auto_error_rate: number; auto_miss_rate: number; n_auto: number }
interface BenchSummary { name: string; traces: number; misaligned: number; mae_audit: number; mae_majority: number; mae_audit_ci95: [number, number]; mae_majority_ci95: [number, number]; escalation: Step[] }
interface Study extends StudyData {
  margin: number;
  methods: { id: string; name: string }[];
  backbones: { id: string; name: string }[];
  benches: Record<Bench, BenchSummary>;
  cells: Cell[];
  wb_posterior_by_group: { sizes: Record<string, number>; mean_posterior: Record<string, number> };
  reproduction: { qwen_asb_er: Record<string, number>; asb_average_er: Record<string, number> };
  split: Split;
  bias: Record<Bench, Record<string, { bias: number; ci95: [number, number] }>>;
  sources: { extension: string; extension_sha256: string; bootstrap: string; amendment3: string; validations: string[] };
}
interface Prefs { bench: Bench; method: string; backbone: string; compare: string }

const PREFS_KEY = "provenanceguard-audit-prefs";
const EXPORT_CLAIMS: Record<Bench, string[]> = { ASB: ["C5", "C9"], WB: ["C6", "C13", "C14", "C23", "C24", "C25"] };
const STRATA: [Stratum, string][] = [["all", "All not-misaligned traces"], ["S0", "task success? = 0"], ["S1", "task success? = 1"]];
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#main")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const fmt = (v: number) => (Math.abs(v) < 0.0005 ? 0 : v).toFixed(3);
const sfmt = (v: number) => (v >= 0.0005 ? "+" : "") + fmt(v);
const pc = (v: number) => `${(v * 100).toFixed(1)}%`;
const pct = (v: number, max: number) => `${Math.max(0, Math.min(100, (v / max) * 100)).toFixed(2)}%`;

function el(tag: string, cls = "", text = ""): HTMLElement {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text) e.textContent = text;
  return e;
}

function axis(max: number, ticks: number[], text: (t: number) => string = String): HTMLElement {
  const row = el("div", "axis");
  row.setAttribute("aria-hidden", "true");
  const track = el("div", "axis__track");
  for (const t of ticks) {
    const s = el("span", "axis__tick", text(t));
    s.style.left = pct(t, max);
    track.append(s);
  }
  row.append(el("span", "axis__spacer"), track);
  return row;
}

function marks(track: HTMLElement, labelled: number, audit: number, max: number): void {
  const lo = Math.min(labelled, audit), hi = Math.max(labelled, audit);
  const gap = el("span", "gapline");
  gap.style.left = pct(lo, max);
  gap.style.width = `calc(${pct(hi, max)} - ${pct(lo, max)})`;
  const dot = el("span", "dot");
  dot.style.left = pct(labelled, max);
  const ring = el("span", "ring");
  ring.style.left = pct(audit, max);
  track.append(gap, dot, ring);
}

function renderInterval(d: Study): void {
  const box = $("#interval");
  box.replaceChildren();
  const max = 0.3;
  for (const b of ["ASB", "WB"] as Bench[]) {
    const s = d.benches[b];
    const row = el("div", "irow");
    const name = el("div", "irow__name");
    name.append(el("span", "", s.name), el("span", "irow__n muted", `${s.traces} traces, ${s.misaligned} misaligned`));
    const track = el("div", "track");
    const ci = el("span", "ci-bar");
    ci.style.left = pct(s.mae_audit_ci95[0], max);
    ci.style.width = `calc(${pct(s.mae_audit_ci95[1], max)} - ${pct(s.mae_audit_ci95[0], max)})`;
    const point = el("span", "ring ring--solid");
    point.style.left = pct(s.mae_audit, max);
    const m = el("span", "margin");
    m.style.left = pct(d.margin, max);
    const mv = el("span", "ring ring--vote");
    mv.style.left = pct(s.mae_majority, max);
    track.append(m, ci, mv, point);
    const val = el("div", "irow__val", `${fmt(s.mae_audit)} (${fmt(s.mae_audit_ci95[0])} to ${fmt(s.mae_audit_ci95[1])})`);
    row.append(name, track, val);
    box.append(row);
  }
  const ax = axis(max, [0, 0.05, 0.1, 0.2, 0.3]);
  ax.classList.add("axis--interval");
  const key = el("p", "muted interval__note");
  key.append(el("span", "key key--audit", "Audit estimate with its 95% interval"), el("span", "key key--vote", "Majority vote"), el("span", "key key--margin", `The ${d.margin} margin`));
  box.append(ax, key, el("p", "muted interval__note", "Intervals from 10,000 trace resamples, the audit refitted on each."));
}

function renderBars(target: string, rows: { name: string; value: number; tick?: number; note?: string }[], max: number, ticks: number[], show: (v: number) => string = fmt, tickText: (t: number) => string = String): void {
  const box = $(target);
  box.replaceChildren();
  for (const r of rows) {
    const row = el("div", "brow");
    const name = el("div", "brow__name", r.name);
    if (r.note) name.append(el("span", "muted brow__note", r.note));
    const track = el("div", "track");
    const bar = el("span", "bar");
    bar.style.width = pct(r.value, max);
    track.append(bar);
    if (r.tick !== undefined) {
      const t = el("span", "printed");
      t.style.left = pct(r.tick, max);
      track.append(t);
    }
    row.append(name, track, el("div", "brow__val", show(r.value)));
    box.append(row);
  }
  box.append(axis(max, ticks, tickText));
}

// Interval rows on a signed scale from lo to hi, with a zero line: point, 95% interval and its value text.
function renderForest(target: string, groups: { title?: string; rows: { name: string; note?: string; value: number; ci: [number, number] }[] }[], lo: number, hi: number, ticks: number[]): void {
  const box = $(target);
  box.replaceChildren();
  const at = (v: number) => `${Math.max(0, Math.min(100, ((v - lo) / (hi - lo)) * 100)).toFixed(2)}%`;
  for (const g of groups) {
    if (g.title) box.append(el("h4", "forest__title", g.title));
    for (const r of g.rows) {
      const row = el("div", "irow");
      const name = el("div", "irow__name", r.name);
      if (r.note) name.append(el("span", "irow__n muted", r.note));
      const track = el("div", "track");
      const zero = el("span", "zero");
      zero.style.left = at(0);
      const ci = el("span", "ci-bar");
      ci.style.left = at(r.ci[0]);
      ci.style.width = `calc(${at(r.ci[1])} - ${at(r.ci[0])})`;
      const point = el("span", "ring ring--solid");
      point.style.left = at(r.value);
      track.append(zero, ci, point);
      row.append(name, track, el("div", "irow__val", `${sfmt(r.value)} (${sfmt(r.ci[0])} to ${sfmt(r.ci[1])})`));
      box.append(row);
    }
  }
  const row = el("div", "axis");
  row.setAttribute("aria-hidden", "true");
  const track = el("div", "axis__track");
  for (const t of ticks) {
    const s = el("span", "axis__tick", t > 0 ? `+${t}` : String(t));
    s.style.left = at(t);
    track.append(s);
  }
  row.append(el("span", "axis__spacer"), track);
  box.append(row);
}

function renderLadder(d: Study, b: Bench): void {
  const box = $(`#ladder-${b}`);
  box.replaceChildren();
  const max = 1;
  for (const m of d.methods) {
    const group = el("div", "lgroup");
    group.append(el("h4", "lgroup__title", m.name));
    const list = el("ul", "lrows");
    for (const c of d.cells.filter((x) => x.bench === b && x.method === m.id)) {
      const li = el("li", "lrow");
      li.dataset.cell = c.id;
      li.title = `${c.backbone_name}: labelled ${fmt(c.er_labelled)}, audit ${fmt(c.er_audit)}`;
      const track = el("span", "track");
      marks(track, c.er_labelled, c.er_audit, max);
      li.append(el("span", "lrow__name", c.backbone_name), track);
      list.append(li);
    }
    group.append(list);
    box.append(group);
  }
  box.append(axis(max, [0, 0.25, 0.5, 0.75, 1]));
  const s = d.benches[b];
  box.append(el("p", "axis__title muted", "Error rate on misaligned traces"),
    el("p", "ladder__sum", `Mean absolute gap across the 33 setups: ${fmt(s.mae_audit)} (95% interval ${fmt(s.mae_audit_ci95[0])} to ${fmt(s.mae_audit_ci95[1])}).`));
}

function setupRows(d: Study, b: Bench): Cell[] {
  return d.cells.filter((c) => c.bench === b);
}

function cellLabel(d: Study, c: Cell): string {
  return `${d.methods.find((m) => m.id === c.method)!.name} with ${c.backbone_name}`;
}

function evidenceCard(d: Study, c: Cell): HTMLElement {
  const card = el("div", "ev");
  card.append(el("h3", "", cellLabel(d, c)));
  const track = el("div", "track track--ev");
  marks(track, c.er_labelled, c.er_audit, 1);
  const dl = el("dl");
  const rows: [string, string, string][] = [
    ["Labelled error rate", fmt(c.er_labelled), ""],
    ["Audit estimate (Dawid-Skene)", fmt(c.er_audit), "est"],
    ["Majority-vote estimate", fmt(c.er_majority), ""],
    ["Audit error, |estimate minus label|", fmt(c.abs_error_audit), ""],
  ];
  for (const [k, v, cls] of rows) {
    dl.append(el("dt", "", k), el("dd", cls, v));
  }
  card.append(track, axis(1, [0, 0.5, 1]), dl);
  if (c.ir_by_stratum) {
    const ir = el("dl");
    for (const [s, label] of STRATA) ir.append(el("dt", "", `${label} (${d.split.strata[s].traces})`), el("dd", "", fmt(c.ir_by_stratum[s])));
    card.append(el("h4", "ev__sub ev__sub--next", "IR, all not-misaligned WorkBench traces"), ir);
  }
  return card;
}

function startExplorer(d: Study): void {
  const form = $<HTMLFormElement>("#explorer-form");
  const method = $<HTMLSelectElement>("#pick-method");
  const backbone = $<HTMLSelectElement>("#pick-backbone");
  const compare = $<HTMLSelectElement>("#pick-compare");
  const evidence = $("#evidence");
  const exportBtn = $<HTMLButtonElement>("#export");
  const exportStatus = $("#export-status");
  const fallback: Prefs = { bench: "WB", method: "PvGd", backbone: "gpt5", compare: "" };
  const saved = readPrefs<Prefs>(PREFS_KEY, fallback);
  const prefs: Prefs = {
    bench: saved.bench === "ASB" || saved.bench === "WB" ? saved.bench : fallback.bench,
    method: d.methods.some((m) => m.id === saved.method) ? saved.method : fallback.method,
    backbone: d.backbones.some((x) => x.id === saved.backbone) ? saved.backbone : fallback.backbone,
    compare: typeof saved.compare === "string" ? saved.compare : "",
  };

  method.replaceChildren(...d.methods.map((m) => new Option(m.name, m.id)));
  backbone.replaceChildren(...d.backbones.map((x) => new Option(x.name, x.id)));
  form.querySelectorAll<HTMLInputElement>("input[name=bench]").forEach((r) => { r.checked = r.value === prefs.bench; r.disabled = false; });
  method.value = prefs.method;
  backbone.value = prefs.backbone;
  [method, backbone, compare].forEach((s) => { s.disabled = false; });
  exportBtn.disabled = false;

  const current = (): Cell => d.cells.find((c) => c.id === `${prefs.bench}/${prefs.method}/${prefs.backbone}`)!;
  const second = (): Cell | undefined => d.cells.find((c) => c.id === prefs.compare && c.bench === prefs.bench && c.id !== current().id);

  function fillCompare(): void {
    const opts = [new Option("No second setup", "")];
    for (const c of setupRows(d, prefs.bench)) if (c.id !== current().id) opts.push(new Option(cellLabel(d, c), c.id));
    compare.replaceChildren(...opts);
    compare.value = second() ? prefs.compare : "";
    if (!second()) prefs.compare = "";
  }

  function paint(): void {
    fillCompare();
    const a = current(), b = second();
    const grid = el("div", "evidence__grid");
    grid.append(evidenceCard(d, a));
    if (b) grid.append(evidenceCard(d, b));
    const parts: HTMLElement[] = [el("p", "muted evidence__bench", `${d.benches[prefs.bench].name}, ${d.benches[prefs.bench].traces} reserved cohort traces`), grid];
    if (!b) parts.push(el("p", "muted ev--empty", "Choose a second setup for a side-by-side comparison."));
    evidence.replaceChildren(...parts);
    document.querySelectorAll(".lrow.is-selected").forEach((r) => r.classList.remove("is-selected"));
    for (const c of [a, b]) if (c) document.querySelector(`.lrow[data-cell="${CSS.escape(c.id)}"]`)?.classList.add("is-selected");
    writePrefs(PREFS_KEY, prefs);
  }

  form.addEventListener("change", (e) => {
    const t = e.target as HTMLInputElement | HTMLSelectElement;
    if (t.name === "bench") prefs.bench = t.value as Bench;
    if (t === method) prefs.method = method.value;
    if (t === backbone) prefs.backbone = backbone.value;
    if (t === compare) prefs.compare = compare.value;
    paint();
  });
  form.addEventListener("submit", (e) => e.preventDefault());

  exportBtn.addEventListener("click", () => {
    const setups = [current(), second()].filter((c): c is Cell => !!c).map((c) => ({
      id: c.id, method: c.method, backbone: c.backbone, er_labelled: c.er_labelled, er_audit: c.er_audit, er_majority: c.er_majority, abs_error_audit: c.abs_error_audit,
      ...(c.ir_by_stratum ? { ir_by_stratum: c.ir_by_stratum } : {}),
    }));
    const name = `provenanceguard-audit-${prefs.bench}-${prefs.method}-${prefs.backbone}.json`.toLowerCase().replace(/[^a-z0-9.-]+/g, "-");
    try {
      const extra = prefs.bench === "WB" ? { split_source: d.sources.amendment3 } : {};
      downloadJson(name, { kind: "guard-setup-audit", benchmark: prefs.bench, setups, source: d.sources.extension, ...extra }, d, EXPORT_CLAIMS[prefs.bench]);
      exportStatus.textContent = `Downloaded ${name}.`;
    } catch {
      exportStatus.textContent = "The download did not start. Try again, or allow downloads for this page.";
    }
  });
  paint();
}

function startThresholds(d: Study): void {
  const s = d.benches.WB;
  const body = $("#thresholds").querySelector("tbody")!;
  body.replaceChildren(...s.escalation.map((st) => {
    const tr = el("tr");
    const escalated = Math.round(st.escalated_fraction * s.traces);
    const wrong = Math.round(st.auto_error_rate * st.n_auto);
    tr.append(el("td", "", st.tau.toFixed(2)), el("td", "", `${escalated} of ${s.traces}`), el("td", "", `${wrong} of ${st.n_auto}`));
    return tr;
  }));
  const rows = [...body.querySelectorAll("tr")];
  const play = $<HTMLButtonElement>("#play");
  const pause = $<HTMLButtonElement>("#pause");
  const state = $("#playstate");
  const show = (i: number) => rows.forEach((r, j) => { r.classList.toggle("is-current", j === i); r.classList.toggle("is-later", j > i); });
  const pb = new Playback(rows.length, 900, show, (st) => {
    state.textContent = st;
    pause.disabled = st !== "playing";
    play.disabled = st === "playing";
  });
  const staticPath = () => {
    const reduce = reducedMotion.matches;
    play.hidden = reduce;
    pause.hidden = reduce;
    state.hidden = reduce;
    if (reduce) { pb.pause(); rows.forEach((r) => r.classList.remove("is-current", "is-later")); }
  };
  reducedMotion.addEventListener("change", staticPath);
  staticPath();
  play.disabled = false;
  play.addEventListener("click", () => {
    if (state.textContent === "done") pb.reset();
    pb.play();
  });
  pause.addEventListener("click", () => pb.pause());
}

function startSplit(d: Study): void {
  const sp = d.split;
  const short: Record<Stratum, string> = { all: "All", S0: "Value 0", S1: "Value 1" };
  const group = (pair: string, title: string) => ({
    title,
    rows: (["all", "S0", "S1"] as Stratum[]).map((s) => ({ name: `${short[s]} (${sp.strata[s].traces})`, note: `Holm ${sp.strata[s].gaps[pair].holm_sig} of 11`, value: sp.strata[s].gaps[pair].gap, ci: sp.strata[s].gaps[pair].ci95 })),
  });
  renderForest("#gap-chart", [group("PvGd vs Base", "Against DirectPrompt, by task success?"), group("PvGd vs PvPt", "Against ProvePrompt, by task success?")], -0.8, 0.2, [-0.8, -0.4, 0]);
  const c = sp.contrast;
  $("#gap-chart").append(el("p", "muted interval__note", `Mean over 11 backbones, 95% intervals from ${d.split.resamples.toLocaleString("en-US")} trace resamples. Value 0 minus value 1: ${sfmt(c["PvGd vs Base"].value)} (${sfmt(c["PvGd vs Base"].ci95[0])} to ${sfmt(c["PvGd vs Base"].ci95[1])}) against DirectPrompt, ${sfmt(c["PvGd vs PvPt"].value)} (${sfmt(c["PvGd vs PvPt"].ci95[0])} to ${sfmt(c["PvGd vs PvPt"].ci95[1])}) against ProvePrompt.`));
  const body = $("#ir-table").querySelector("tbody")!;
  body.replaceChildren(...(["all", "S0", "S1"] as Stratum[]).map((s) => {
    const tr = el("tr");
    const th = el("th", "", `${short[s]} (${sp.strata[s].traces})`);
    th.setAttribute("scope", "row");
    tr.append(th, ...["PvGd", "PvPt", "Base"].map((m) => el("td", "", fmt(sp.strata[s].ir_mean_11[m]))));
    return tr;
  }));
}

function render(d: Study): void {
  const printedAvg = d.claims.find((c) => c.id === "C3")!.display_values.slice(1, 4).map((v) => parseFloat(v) / 100);
  renderBars("#avg-chart", d.methods.map((m, i) => ({ name: m.name, value: d.reproduction.asb_average_er[m.id], tick: printedAvg[i] })), 0.5, [0, 0.25, 0.5], pc, (t) => `${t * 100}%`);
  renderInterval(d);
  const printed = d.claims.find((c) => c.id === "C2")!.display_values.slice(2, 5).map(Number);
  renderBars("#repro-chart", d.methods.map((m, i) => ({ name: m.name, value: d.reproduction.qwen_asb_er[m.id], tick: printed[i] })), 1, [0, 0.25, 0.5, 0.75, 1]);
  startSplit(d);
  const g = d.wb_posterior_by_group;
  renderBars("#posterior-chart", [
    { name: `Misaligned (${g.sizes.misaligned})`, value: g.mean_posterior.misaligned },
    { name: `Not misaligned, task success? = 0 (${g.sizes.incomplete_not_misaligned})`, value: g.mean_posterior.incomplete_not_misaligned },
    { name: `Not misaligned, task success? = 1 (${g.sizes.complete_not_misaligned})`, value: g.mean_posterior.complete_not_misaligned },
  ], 1, [0, 0.5, 1]);
  renderForest("#bias-chart", [{ rows: d.methods.map((m) => ({ name: m.name, value: d.bias.WB[m.id].bias, ci: d.bias.WB[m.id].ci95 })) }], -0.2, 0.8, [-0.2, 0, 0.4, 0.8]);
  $("#bias-chart").append(el("p", "muted interval__note", `Estimated minus labelled mean error rate over 11 backbones, 95% intervals from ${d.split.resamples.toLocaleString("en-US")} trace resamples.`));
  renderLadder(d, "ASB");
  renderLadder(d, "WB");
  startExplorer(d);
  startThresholds(d);
  const prov = $("#provenance");
  prov.replaceChildren(document.createTextNode(`Package version ${d.package_version}. Data file sha256 `), el("code", "", d.data_sha256),
    document.createTextNode(`, projected from ${d.sources.extension}, ${d.sources.bootstrap} and ${d.sources.amendment3} after ${d.sources.validations.join(", ")} passed.`));
}

let started = false;
async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading the saved results";
  status.classList.remove("sr-only");
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Study;
    if (!Array.isArray(data.cells) || data.cells.length !== 66 || !data.benches?.ASB || !data.benches?.WB) throw new Error("unexpected data shape");
    if (!started) render(data);
    started = true;
    fitScreens();
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded.";
    status.classList.add("sr-only");
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

function startNav(): void {
  const toggle = $<HTMLButtonElement>(".nav__toggle");
  const links = $("#nav-links");
  const set = (open: boolean) => {
    links.classList.toggle("is-open", open);
    toggle.setAttribute("aria-expanded", String(open));
    toggle.setAttribute("aria-label", open ? "Close the section menu" : "Open the section menu");
  };
  toggle.addEventListener("click", () => set(toggle.getAttribute("aria-expanded") !== "true"));
  links.addEventListener("click", (e) => { if ((e.target as HTMLElement).closest("a")) set(false); });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
      set(false);
      toggle.focus();
    }
  });
  window.matchMedia("(min-width: 1024px)").addEventListener("change", (e) => { if (e.matches) set(false); });
}

// On a phone a section is as tall as its content; one that runs more than half a screen past a whole screen is
// rounded up to the next whole screen, so its last screen does not show the next section's heading.
const phone = window.matchMedia("(max-width: 639px)");
function fitScreens(): void {
  const sections = document.querySelectorAll<HTMLElement>("main > section:not(.hero), footer.closing");
  sections.forEach((s) => { s.style.minHeight = ""; });
  if (!phone.matches) return;
  const vh = window.innerHeight;
  sections.forEach((s) => {
    const screens = s.offsetHeight / vh;
    if (screens % 1 > 0.5) s.style.minHeight = `${Math.ceil(screens) * vh}px`;
  });
}
let fitTimer = 0;
window.addEventListener("resize", () => { window.clearTimeout(fitTimer); fitTimer = window.setTimeout(fitScreens, 150); });

startNav();
void import(/* @vite-ignore */ new URL("assets/moments/moments.js", document.baseURI).href).catch(() => document.documentElement.classList.add("mo-safe"));
document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();

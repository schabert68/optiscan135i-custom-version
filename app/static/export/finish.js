// What is done to a frame at the end and said about it (app/scans/finish.py): straighten and crop of the frame shown, the
// details of the photographs, the pattern of the file names, the contact sheet. The server keeps the first two beside the
// scan (GET and PUT /api/finish); the pattern and the look of the contact sheet are choices of the person (prefs.js).
import { pref, setPref } from "../shared/prefs.js";

const $ = (id) => document.getElementById(id);
const SHAPES = { "": "As the frame", "3:2": "3:2 (35 mm)", a: "A5, A4, A3 paper", "4:3": "4:3", "5:4": "5:4 (10 × 8 in)", "7:5": "7:5 (7 × 5 in)", "16:9": "16:9", "1:1": "Square" };
const ROLL = ["name", "film", "camera", "lens", "date", "place", "author", "copyright", "keywords"];
const NAMES = { "": "Usual names", "{name}_{frame}": "Name, frame", "{name}_{film}_{frame}": "Name, film, frame", "{date}_{name}_{frame}": "Date, name, frame" };

let host = null;  // what export.js gives: shown() the number of the frame shown, frame() that frame, ticked(), redraw(), note(), first() the first ticked target, reveal()
let of = "";  // the scan the kept finish is of
let kept = { roll: {}, frames: {}, sizes: {} };
let waiting = Promise.resolve(), timer = 0, sent = 0, owed = null;  // the changes not sent yet: {n: number of the frame, frame, roll}

const own = () => kept.frames[host.shown()] || {};
export const pattern = () => { const t = pref("names", ""); return typeof t === "string" ? t : ""; };
export const flush = () => { clearTimeout(timer); send(); return waiting; };  // before an export: what was set a moment ago counts

function send() {
  if (!owed) return;
  const now = owed, scan = of, mine = ++sent;
  owed = null;
  const body = { ...(now.frames ? { frames: now.frames } : {}), ...(now.roll ? { roll: now.roll } : {}) };
  waiting = waiting.then(async () => {
    const r = await fetch(`/api/finish?scan=${encodeURIComponent(scan)}`, { method: "PUT", body: JSON.stringify(body) });
    if (r.status === 409) return;  // another scan is open by now
    const out = await r.json();
    if (!r.ok) throw new Error(out.error || r.status);
    if (of !== scan) return;
    if (!owed && mine === sent) kept = out;  // else what was set since is on its way still, and newer
    drawSize();
    if (now.frames) host.redraw();
  }).catch((e) => host.note(`Not kept: ${e.message}`));
}
function later(change, wait = 350) {
  owed = { ...(owed || {}), ...change, ...(change.frames ? { frames: { ...(owed?.frames || {}), ...change.frames } } : {}) };
  clearTimeout(timer);
  timer = setTimeout(send, wait);
}
function set(part) {
  const n = host.shown();
  if (!n || !of) return;
  kept.frames[n] = { ...own(), ...part };
  later({ frames: { [n]: kept.frames[n] } });
  drawFrame();
}

// ---------- the controls of the frame shown ----------
let drawnAngle = 0;  // of the picture on the screen
const degrees = (v) => `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(1)}°`;
function drawFrame() {
  const f = own(), a = f.angle || 0;
  $("fin-angle").value = a;
  $("fin-angle").nextElementSibling.textContent = degrees(a);
  $("fin-shape").value = f.shape || "";
  $("fin-x").value = 100 * (f.x || 0);
  $("fin-y").value = 100 * (f.y || 0);
  $("fin-x").nextElementSibling.textContent = Math.round(100 * (f.x || 0));
  $("fin-y").nextElementSibling.textContent = Math.round(100 * (f.y || 0));
  $("fin-x").disabled = $("fin-y").disabled = !a && !f.shape;
  if (document.activeElement !== $("fin-caption")) $("fin-caption").value = f.caption || "";
  if (document.activeElement !== $("fin-date")) $("fin-date").value = f.date || "";
  $("fin-reset").disabled = !a && !f.shape;
  drawSize();
}
export function drawSize() {
  const s = kept.sizes?.[host.shown()], f = own();
  $("fin-size").textContent = !(f.angle || f.shape) ? "" : host.format() === "dng" ? "Not for the DNG, which is written as scanned. Choose TIFF or JPEG to see it."
    : s ? `${s[0]} × ${s[1]} pixels at full size` : "";
}
export function shown(angle) {  // the picture on the screen is the server's again: no turn of the page on top of it
  drawnAngle = angle ?? own().angle ?? 0;
  $("ex-preview-img").style.transform = "";
}
const grid = (on) => $("ex-preview").classList.toggle("levelling", on);

function drawRoll() {
  for (const k of ROLL) if (document.activeElement !== $(`roll-${k}`)) $(`roll-${k}`).value = kept.roll[k] || "";
  drawExample();
}

// ---------- the names of the files ----------
const WORDS = ["name", "film", "camera", "date"];  // those with a field under the choice: the same as under Photo details
const TOKENS = [...WORDS, "scan", "frame"];
const field = (k) => document.querySelector(`#ex-names-ask [data-word="${k}"] input`);
const mine = () => pref("namesOwn", false) === true || !(pattern() in NAMES);  // a pattern of one's own may read as one of the list
// as clean_pattern there: a word in brackets that is none of TOKENS is the person's own and stays, without its brackets
const clean = (p) => p.split(new RegExp(`\\{\\s*(${TOKENS.join("|")})\\s*\\}`, "i")).map((s, i) => (i % 2 ? `{${s.toLowerCase()}}` : s.replace(/[{}]/g, ""))).join("").trim();
// the name of one file, as app/scans/finish.py (file_name) makes it
function fileName(p, words) {
  if (!p.includes("{frame}")) p += "-{frame}";
  for (const t of TOKENS) if (!words[t]) p = p.replace(new RegExp(`[ _.\\-]*\\{${t}\\}`, "g"), "");
  return p.replace(/\{(\w+)\}/g, (_, w) => words[w] ?? "").normalize("NFC").replace(/[/\\:*?"<>|]+/g, "-").replace(/\s+/g, " ").replace(/^[ ._-]+|[ ._-]+$/g, "");
}
function drawExample() {
  const chosen = mine(), ask = chosen || pattern() !== "", typing = document.activeElement;
  $("ex-names").value = chosen ? "own" : pattern();
  $("ex-names-ask").hidden = !ask;
  $("ex-names-line").hidden = $("ex-names-add").hidden = !chosen;
  if (typing !== $("ex-names-own")) $("ex-names-own").value = pattern();
  const p = clean(chosen ? $("ex-names-own").value : pattern());  // as typed so far
  const words = { scan: of, frame: String(host.frame()?.label ?? host.frame()?.number ?? 1) };
  for (const k of WORDS) {
    const el = field(k);
    el.parentElement.hidden = !of || !p.includes(`{${k}}`);
    if (typing !== el) el.value = kept.roll[k] || "";
    words[k] = el.value.trim();
  }
  words.date = own().date || words.date;
  $("ex-names-note").textContent = !ask || !of ? "" : !p ? "Type a name above. Till then the usual names are used."
    : `Example: ${fileName(p, words) || `frame-${words.frame}`}`;
}

// ---------- the start, and another scan ----------
export async function load(scan) {
  if (scan !== of) { await flush(); of = scan; kept = { roll: {}, frames: {}, sizes: {} }; }
  drawAll();
  if (!scan) return;
  try {
    await waiting;
    const at = sent, r = await fetch("/api/finish");
    const out = r.ok ? await r.json() : null;
    if (out && of === scan && out.scan === scan && !owed && at === sent) { kept = out; drawAll(); }
  } catch { /* shown empty; asked again when the window is shown */ }
}
export function drawAll() {
  drawFrame();
  drawRoll();
  const n = host.shown();
  $("fin").hidden = $("details").hidden = !of || !n;
  $("fin-of").textContent = n ? `Frame ${host.frame()?.label ?? n}` : "";
  $("ex-sheet").disabled = !of || !host.ticked().length;
}

export function begin(given) {
  host = given;
  const options = (el, list) => el.replaceChildren(...Object.entries(list).map(([v, t]) => new Option(t, v)));
  options($("fin-shape"), SHAPES);
  options($("ex-names"), { ...NAMES, own: "My own pattern" });
  const slide = $("fin-angle");
  slide.addEventListener("input", () => {  // at once by the page; the picture itself comes when the slider rests
    $("ex-preview-img").style.transform = `rotate(${+slide.value - drawnAngle}deg)`;
    grid(true);
    set({ angle: +slide.value });
  });
  for (const id of ["fin-angle", "fin-x", "fin-y"]) {
    $(id).addEventListener("change", () => { grid(false); $(id).blur(); });
    $(id).parentElement.addEventListener("dblclick", () => { grid(false); set({ [id.slice(4)]: 0 }); });
  }
  $("fin-x").addEventListener("input", () => set({ x: +$("fin-x").value / 100 }));
  $("fin-y").addEventListener("input", () => set({ y: +$("fin-y").value / 100 }));
  $("fin-shape").onchange = () => set({ shape: $("fin-shape").value, x: 0, y: 0 });
  $("fin-reset").onclick = () => set({ angle: 0, shape: "", x: 0, y: 0 });
  $("fin-all").onclick = () => {  // the shape only: every frame slopes in its own way
    const shape = own().shape || "", frames = {};
    for (const n of host.ticked()) { kept.frames[n] = { ...(kept.frames[n] || {}), shape, x: 0, y: 0 }; frames[n] = kept.frames[n]; }
    later({ frames }, 0);
    drawFrame();
  };
  $("fin-caption").onchange = () => set({ caption: $("fin-caption").value });
  $("fin-date").onchange = () => { set({ date: $("fin-date").value.trim() }); told($("fin-date")); };
  const said = (k, el) => {
    kept.roll = { ...kept.roll, [k]: el.value };
    later({ roll: kept.roll }, 0);
    if (k === "date") told(el);
    drawRoll();
  };
  for (const k of ROLL) $(`roll-${k}`).onchange = () => said(k, $(`roll-${k}`));
  for (const k of WORDS) { field(k).onchange = () => said(k, field(k)); field(k).oninput = drawExample; }
  $("ex-names").onchange = () => {
    const to = $("ex-names").value, was = pattern();
    setPref("namesOwn", to === "own");
    setPref("names", to === "own" ? was : to);
    drawExample();
  };
  $("ex-names-own").oninput = drawExample;
  for (const b of $("ex-names-add").querySelectorAll("button")) b.onclick = () => {  // the word goes where the caret is, or was
    const el = $("ex-names-own"), v = el.value, from = el.selectionStart ?? v.length, to = el.selectionEnd ?? from;
    const before = v.slice(0, from), after = v.slice(to), join = (s) => s && !/[ _.\-]$/.test(s) ? "_" : "";
    const word = `${join(before)}{${b.dataset.add}}${after && !/^[ _.\-]/.test(after) ? "_" : ""}`;
    if (before.length + word.length + after.length > el.maxLength) return;
    el.value = before + word + after;
    el.setSelectionRange(from + word.length, from + word.length);
    setPref("names", el.value.trim());
    drawExample();
  };
  $("ex-names-own").onchange = () => { setPref("names", $("ex-names-own").value.trim()); drawExample(); };
  const look = pref("sheet", {}) || {};
  $("ex-sheet-look").value = ["a4", "a4 black", "a3", "a3 black"].includes(look.look) ? look.look : "a4";
  $("ex-sheet-look").onchange = () => setPref("sheet", { look: $("ex-sheet-look").value });
  $("ex-sheet").onclick = sheet;
}
const told = (el) => host.note(el.value.trim() && !/^\d{4}(-\d\d(-\d\d)?)?$/.test(el.value.trim()) ? "The date is not kept: write 2026, 2026-10 or 2026-10-04." : "");

async function sheet() {
  const [paper, black] = $("ex-sheet-look").value.split(" "), t = host.first(), button = $("ex-sheet");
  button.disabled = true;
  host.note("Making the contact sheet…");
  try {
    await window.optiscanSave?.();
    await flush();
    const r = await fetch(`/api/contact-sheet?scan=${encodeURIComponent(of)}`, { method: "POST", body: JSON.stringify({ frames: host.ticked(), paper, black: !!black, ...(t?.folder ? { folder: t.folder } : {}) }) });
    const out = await r.json();
    if (!r.ok) throw new Error(out.error || r.status);
    host.note(`Contact sheet written: ${out.file}`);
  } catch (e) { host.note(`No contact sheet: ${e.message}`); }
  button.disabled = !host.ticked().length;
}

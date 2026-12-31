"""What the page does when a request fails, run in node over a server of a few lines: the saves of the corrections and Copy to
all frames (main.js), and the Dust page following a repair (dust.html)."""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

STATIC = Path(__file__).resolve().parents[2] / "app" / "static"

# Time is the test's: `after(ms)` lets it pass, timer by timer. A request is answered at once by `answer(url, options)`.
CLOCK = """
let now = 0, timers = [];
globalThis.setTimeout = (f, ms = 0) => { const t = { f, at: now + ms }; timers.push(t); return t; };
globalThis.clearTimeout = (t) => { timers = timers.filter((x) => x !== t); };
const settle = async () => { for (let i = 0; i < 20; i++) await new Promise((r) => setImmediate(r)); };
const after = async (ms) => {
  for (const end = now + ms; ; ) {
    await settle();
    const next = timers.filter((t) => t.at <= end).sort((a, b) => a.at - b.at)[0];
    if (!next) { now = end; return; }
    timers = timers.filter((t) => t !== next); now = next.at; next.f();
  }
};
const nodes = {}, $ = (id) => (nodes[id] ??= { textContent: "", hidden: false, disabled: false, classes: new Set(), classList: { add: (c) => $(id).classes.add(c), remove: (c) => $(id).classes.delete(c), toggle() {} } });
"""
EDIT = """
const kept = {}, sent = []; let down = false, asked = [], yes = true;
globalThis.fetch = async (url, o) => {
  const n = +url.split("/")[3];
  sent.push([now, n]);
  if (down) throw new Error("no answer");
  kept[n] = JSON.parse(o.body); return { ok: true, status: 200, json: async () => ({ rotation: kept[n].rotation }) };
};
globalThis.confirm = (text) => { asked.push(text); return yes; };
globalThis.window = { dispatchEvent() {} }; globalThis.CustomEvent = class {};
const clean = (s) => ({ brightness: s.brightness ?? 0, rotation: s.rotation ?? 0, patch: s.patch ?? [0.5, 0.5, 1] });
const state = { frame: 1, scan: { name: "a", frames: [1, 2, 3].map((number) => ({ number })) }, settings: {} };
for (const n of [1, 2, 3]) state.settings[n] = clean({ rotation: 90 * n });
const cur = () => state.settings[state.frame], dirty = new Set(), known = {};
const updateUi = () => {}, requestRedraw = updateUi, refreshThumb = updateUi, detailView = { request() {} };
let version = 0, saveTimer = 0;
const correct = (n, brightness) => { state.frame = n; cur().brightness = brightness; changed(); };
const footer = () => [$("saved").textContent, $("saved").classes.has("failed")];
"""
REPAIR = """
const get = async () => { const a = answers.shift(); if (a === null) throw new Error("no answer"); return a; };
let frame = 1, marks = [1], note = "", mended = [], mendedOf = 0, mendedMarks = new Set(), fresh = false, job = null, locked = null, stop = null, showed = 0;
globalThis.setInterval = () => 0; globalThis.clearInterval = () => {};
const lock = (v) => { locked = v; }, stoppable = (v) => { stop = v; }, draw = () => {}, tick = draw, refresh = async () => {}, summary = () => "done";
const shown = async () => { showed++; throw new Error("no answer"); };
"""


def part(name: str, first: str, last: str) -> str:
    text = next(STATIC.rglob(name)).read_text(encoding="utf-8")
    i = text.index(first)
    return text[i:text.index(last, i)]


def run(test, *code):
    out = subprocess.run(["node", "--input-type=module", "-"], input="\n".join(code), capture_output=True, text=True, encoding="utf-8", timeout=60, check=False)
    test.assertEqual(out.returncode, 0, out.stderr)
    return json.loads(out.stdout)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class Saves(unittest.TestCase):
    def edit(self, steps: str):
        copy = part("main.js", '  $("copy").onclick = () => {', "  buildCanvasInput();")
        return run(self, CLOCK, EDIT, part("main.js", "let undo = null", "// ---------- controls ----------").replace(part("main.js", "function refreshThumb", "// ---------- controls ----------"), ""), copy, steps)

    def test_a_save_that_failed_is_shown_and_made_again(self):
        got = self.edit("""
down = true; correct(2, 7); await after(500); const failed = footer();
await after(1000); correct(2, 8); const again = footer(); await after(500);
down = false; await after(2500);
console.log(JSON.stringify([failed, again, footer(), kept[2].brightness, timers.length]));""")
        self.assertEqual(got, [["Not saved", True], ["Saving…", False], ["Saved", False], 8, 0])

    def test_the_tries_do_not_pile_up(self):
        got = self.edit("""
down = true; for (let i = 0; i < 50; i++) { correct(1, i); await after(500); }
const before = sent.length; await after(60000);
console.log(JSON.stringify([sent.length - before, timers.length]));""")
        self.assertLessEqual(got[0], 31)  # one every two seconds
        self.assertEqual(got[1], 1)

    def test_nothing_is_tried_again_while_the_frames_get_other_numbers(self):
        """A frame was cut away meanwhile: number 3 is another frame now, and the scan has the same name."""
        got = self.edit("""
down = true; correct(3, 7); await after(500);
between = true; down = false; await after(10000); const tries = sent.length;
console.log(JSON.stringify([tries, kept]));""")
        self.assertEqual(got, [1, {}])

    def test_a_frame_that_is_gone_is_not_asked_for_ever(self):
        got = self.edit("""
down = true; correct(3, 7); await after(400); delete state.settings[3]; await after(5000);
down = false; correct(1, 5); await after(500);
console.log(JSON.stringify([footer()[0], [...dirty], kept[1].brightness]));""")
        self.assertEqual(got, ["Saved", [], 5])

    def test_copy_asks_only_when_it_writes_over_somebodys_work(self):
        got = self.edit("""
const press = () => $("copy").onclick(), said = [], levels = () => [1, 2, 3].map((n) => state.settings[n].brightness);
correct(1, 5); press(); said.push(asked.length, levels());                    // the others hold nothing but their turn
correct(1, 6); press(); said.push(asked.length, levels());                    // nothing but the copy before
correct(3, 9); state.frame = 1; undo = null;
yes = false; press(); said.push([...asked], levels(), undo);                  // no: nothing is changed
yes = true; press(); said.push(levels(), Object.values(state.settings).map((s) => s.rotation));
press(); said.push(asked.length, levels());                                   // the step back does not ask
console.log(JSON.stringify(said));""")
        self.assertEqual(got[:4], [0, [5, 5, 5], 0, [6, 6, 6]])
        self.assertEqual(got[4:7], [["1 other frame has corrections of its own. Copy over them?"], [6, 6, 9], None])
        self.assertEqual(got[7:], [[6, 6, 6], [90, 180, 270], 2, [6, 6, 9]])

    def test_copy_asks_for_the_frame_a_copy_taken_back_came_from(self):
        got = self.edit("""
correct(2, 5); $("copy").onclick(); undoLast(); yes = false;
correct(1, 8); $("copy").onclick();
console.log(JSON.stringify([asked.length, [1, 2, 3].map((n) => state.settings[n].brightness)]));""")
        self.assertEqual(got, [1, [8, 5, 0]])


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class DustFollowsItsRepair(unittest.TestCase):
    def test_to_the_end_past_answers_that_say_nothing_of_it(self):
        """One request without an answer, one while no scan is open for a moment (409), and a picture that does not come."""
        got = run(self, CLOCK, """
const begun = { what: "repair", running: true, frame: 1, queue: [1, 2], repaired: [], boxes: [] };
const answers = [begun, null, { error: "no scan is open yet" }, { ...begun, frame: 2, repaired: [1] }, null, { ...begun, running: false, frame: 2, repaired: [1, 2] }];
""", REPAIR, part("dust.html", "async function follow(n)", "\n// "), """
job = begun; const done = follow(1); await after(5000); await done;
console.log(JSON.stringify([locked, stop, note, showed, answers.length]));""")
        self.assertEqual(got, [False, False, "done", 1, 0])

    def test_a_picture_that_does_not_come_is_said(self):
        got = run(self, CLOCK, """
const begun = { what: "repair", running: true, frame: 1 }, answers = [{ ...begun, running: false }];
""", REPAIR, part("dust.html", "async function follow(n)", "\n// "), """
job = begun; const done = follow(1); await after(5000); await done;
console.log(JSON.stringify([locked, showed, note]));""")
        self.assertEqual(got, [False, 1, "The frame is repaired, but its picture did not come: open the frame again."])

    def test_the_view_stays_as_the_person_has_it(self):
        """Whole and Mark show the repaired frame where they stand, its marks out of the way; a view that is chosen is as ever."""
        got = run(self, CLOCK, """
const API = "/api/dust/", app = {}, old = {}, late = {}, picture = "developed", moves = [];
let opening = 1, sending = null, frame = 1, note = "", marks = [old], mended = [1], mendedMarks = new Set([old]), review = [], repaired = null, repairedInfo = null, repairedOf = null, removed = new Set(), mode = "", fresh = false, ti = 2, aDown = false, hDown = false;
const get = async () => ({ review: [], repaired: { current: true } }), load = async () => "repaired", draw = () => {}, show = draw, fit = () => moves.push("fit"), showPiece = () => moves.push("piece");
const pieces = () => [], marked = () => false, verdict = marked, checked = [];
const seen = () => { const stroke = null, shown = picture, pieced = [], done = marked; """ + "\n".join([part("dust.html", "  const after = ", ", pieced = "), ";", part("dust.html", "  const seen = marks", "\n  if (seen.length)")]) + """
  return [after ? "repaired" : shown, seen.length]; };
""", part("dust.html", "function setMode(m)", "\nfunction go(d)"), part("dust.html", "const takenOut =", "\n// What became"), part("dust.html", "const inRepair =", "\n"), """
const out = {};
for (const m of ["whole", "mark", "check"]) {
  mode = m; fresh = false; repaired = null; marks = [old]; moves.length = 0;
  await shown(1); marks = [old, late];  // and one more speck marked after it
  out[m] = [mode, ti, moves.length, ...seen()];
}
mode = "whole"; await shown(1); setMode("whole"); out.chosen = [mode, ...seen()];
console.log(JSON.stringify(out));""")
        self.assertEqual(got, {"whole": ["whole", 2, 0, "repaired", 1], "mark": ["mark", 2, 0, "repaired", 1], "check": ["check", 2, 0, "repaired", 1],
                               "chosen": ["whole", "developed", 2]})

    def test_a_large_thing_is_drawn_round_and_taken_out_in_one_step(self):
        """A line that comes back to its start goes round a thing. However many strokes a thing took, Undo brings it back at once, and the dust marked between them stays."""
        got = run(self, """
const devicePixelRatio = 1, zoom = 0.2, draw = () => {}, save = draw;
let marks = [], checked = [], review = [], repairedOf = null, removed = new Set(), note = "said", history = [], undone = [];
const line = (r, ...points) => ({ kind: "object", r, points });
""", part("dust.html", "function closed(m)", "\nfunction rub(p)"), part("dust.html", "function inside(p, x, y)", "\nfunction near("),
                  part("dust.html", "function undo()", "\nfunction redo()"), part("dust.html", "const inRepair =", "\nlet said"), part("dust.html", "function asOne()", "\nfunction remove()"), """
const round = Array.from({ length: 41 }, (_, i) => [1000 + 400 * Math.cos(i / 20 * Math.PI), 1000 + 400 * Math.sin(i / 20 * Math.PI)]);
const said = [closed(line(20, ...round)), closed(line(20, ...round.slice(0, 30))), closed(line(20, [5, 5])), closed(line(20, [0, 0], [30, 0], [0, 0])), inside(round, 1000, 1000), inside(round, 1500, 1000)];
const add = (m) => { history.push([marks, checked, review]); marks = marks.concat([m]); };
const speck = { kind: "dust", r: 6, points: [[1, 1]] }, before = { kind: "dust", r: 6, points: [[2, 2]] };
add(before); add(line(20, [10, 10], [90, 10])); add(speck); add(line(20, [10, 40], [90, 40]));
asOne(); undo(); said.push(marks.map((m) => m.kind), marks[1] === speck);
undo(); undo(); said.push(marks.length, note);
// one speck rubbed out and another made between two strokes: as many marks as before, and not the same
history = []; marks = []; add(before); add(line(20, [10, 10], [90, 10]));
history.push([marks, checked, review]); marks = [marks[1], speck]; add(line(20, [10, 40], [90, 40]));
asOne(); undo(); said.push(marks.length == 1 && marks[0] === speck); undo(); said.push(marks.length == 1 && marks[0] === before);
// a thing taken out stays out when a speck is marked after it and the repair is not of the marks of now any more
const thing = line(20, [1, 1]), other = line(20, [5, 5]); removed = new Set([thing]);
said.push([thing, other, speck].map(isRemoved), [thing, other, speck].map(toRemove));
console.log(JSON.stringify(said));""")
        self.assertEqual(got, [True, False, False, False, True, False, ["dust", "dust"], True, 0, "", True, True, [True, False, False], [False, True, False]])

    def test_redo_from_infrared_does_too(self):
        text = (STATIC / "dust.html").read_text(encoding="utf-8")
        loop = re.search(r"async function redoInfrared\(\).*?lock\(false\);", text, re.S)[0]
        self.assertIn("get('repair').catch(() => job); if (now.running !== undefined) job = now;", loop)



if __name__ == "__main__":
    unittest.main()

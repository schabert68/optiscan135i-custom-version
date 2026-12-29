"""The infrared picture of a whole scan at 7200 dpi of a 135i: one pass by the infrared light alone over the whole strip, made
after the scan, laid on it by the dust both show and kept beside it as infrared.raw.

The scanner's part is what the editor's scan of frames has: a quick pass to the far end, whose calibration takes the white lines of
that light, then the infrared pass on the way back (docs/protocol/infrared.md; of135i.infrared_pass is the same as a command). What
is new is only that it follows a scan at 7200.

infrared.raw is kept at half the scan's lines and pixels, 3600 dpi each way: the infrared picture is softer than that, and everything
that reads one for dust is set for it (optiscan/picture/infrared.py: stored, Halved)."""

from __future__ import annotations

import shutil
from pathlib import Path

import numpy as np

from app.scanning import joins
from optiscan.core import stored
from optiscan.film import frames
from optiscan.picture import infrared, threads
from optiscan.plustek.chip import session
from optiscan.plustek.driver import room_problem
from optiscan.plustek.sequences import framescan, widescan

FOLDER = "infrared-pass"  # in the scan's folder, while it is made


def pieces() -> list:
    """[(first line, line after)] of a pass at 3600: a piece of the strip for each window of the holder, cut in the middle of the bars."""
    w = frames.WINDOWS
    cuts = [w[0][0] - 130, *((a[1] + b[0]) // 2 for a, b in zip(w, w[1:])), w[-1][1] + 130]
    return list(zip(cuts, cuts[1:]))


def scan(driver, out: Path, dpi: int, told=lambda what, lines: None) -> dict:
    """The two passes, sent through the driver's own calls; the holder is home afterwards, whatever happens. Returns {"path", "dpi", "lines",
    "first_line" (of the pass, in lines of 3600)}. `told(what, lines)`: before each of the two, "preview" and "infrared"."""
    if problem := room_problem(out, (session.pass_lines(framescan.PREVIEW_DPI) + session.pass_lines(3600) * dpi // 3600) * widescan.LINE_BYTES * 3 // 2
                               + 3 * session.pass_lines(3600) * session.LINE_BYTES):
        from optiscan.plustek.driver import Refused
        raise Refused(problem, "disk")
    before, driver.infrared_separate = driver.infrared_separate, True
    try:
        told("preview", session.pass_lines(framescan.PREVIEW_DPI))
        driver.strip_preview(out / "preview", True)
        first, per = driver.strip_position or framescan.far_end(), 3600 // dpi
        lines = (first - framescan.LEAST_FIRST_LINE) // per
        whole = {"first_line": first, "lines": lines, "exposure": 1, "here": True, "reverse": True, "infrared": True, "dpi": dpi, "at_line": first - lines * per}
        told("infrared", lines)
        driver.strip_frames(out / "pass", [whole])
    finally:
        driver.infrared_separate = before
        if driver.strip_open:  # nobody else brings the holder home
            driver.strip_home()
    return {"path": out / "pass" / "frame-1.raw", "dpi": dpi, "lines": lines, "first_line": first - lines * per}


def light(sent, made: dict, a: int, b: int) -> np.ndarray:
    """Lines a..b of the strip (at 3600) of the infrared pass `sent`, which ran from the far end, as infrared.of_pass gives them:
    only as many of its lines are read, for the whole pass is a gigabyte."""
    per, shift, lines = 3600 // made["dpi"], frames.shift(made["dpi"]), sent[::-1]
    rows = np.clip(np.arange(a, b) - made["first_line"], 0, len(lines) * per - 1)
    lo, hi = int(rows[0]) // per, min(len(lines), int(rows[-1]) // per + 1 + max(shift))
    return infrared.of_pass(lines[lo:hi], shift, per)[rows - lo * per]


def lay(scan_dir: Path, made: dict) -> dict:
    """infrared.raw (and infrared.json) of the scan in `scan_dir`, a pass at 7200 of 10368 pixels a line, from what `scan` made.
    Returns {"sure": the pieces laid by their dust, "of"}."""
    width, whole = frames.WIDTH, session.pass_lines(3600)
    work = made["path"].parent.parent / "laid"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    colour = stored.mapped(scan_dir / "pass.raw").reshape(-1, 2 * width, 3)
    sent = stored.mapped(made["path"]).reshape(-1, width, 3)
    parts = pieces()
    for n, (a, b) in enumerate(parts, 1):
        with open(work / f"part-{n}.raw", "wb") as f:
            for piece in threads.in_order(lambda y, b=b: infrared.halved(colour, y, min(b, y + 512)), range(a, b, 512)):
                f.write(piece.tobytes())
        light(sent, made, a, b).tofile(work / (joins.INFRARED_PART % n))
    late = joins.infrared_place(work, len(parts), width)
    said = joins.jsonfile.read(work / "infrared.json") if (work / "infrared.json").exists() else {}
    joins.join_infrared(work, None, [a for a, _ in parts], late, frames.DPI, width, [b - a for a, b in parts])
    if (work / infrared.FILE).stat().st_size != whole * width * 2:
        raise ValueError("the infrared picture is not of the size of the strip")
    for name in ("infrared.json", infrared.FILE):  # the picture last: with it the scan has infrared
        if (work / name).exists():
            (work / name).replace(scan_dir / name)
    laid = said.get("frames") if isinstance(said.get("frames"), dict) else {}
    return {"sure": sum(1 for f in laid.values() if isinstance(f, dict) and f.get("by") == "dust"), "of": len(parts)}

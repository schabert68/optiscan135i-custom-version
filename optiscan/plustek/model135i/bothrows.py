"""A 135i's whole scan at 7200 dpi (of135i.Run.scan, the vendor's sequence) made into the pass.raw the editor reads.

Such a scan has lines of 10512 pixels, 7200 per inch across, from the sensor's two rows: the even pixels see a place of the
film ROWS lines apart from the odd ones beside them (docs/protocol/opticfilm-135i.md, "The second run"). The chip has the
shading applied already. Here the rows are brought to the same line, and a line keeps its first 10368 pixels, as the
editor's wide passes of a 135 (optiscan/picture/wide.py). Which row is the early one is measured in the scan itself;
where the film shows nothing of it, it is taken as on the 135. Nothing here talks to the scanner; needs numpy."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from optiscan.core import atomic, stored
from optiscan.plustek import models
from optiscan.plustek.chip import session

DPI = 7200
ROWS = 4        # lines of 7200 between the two rows
PIXELS = 2 * session.LINE_PIXELS
CHUNK = 256
CLEAR = 0.02    # how much better one order must fit than the other to be believed


def fits(raw: np.ndarray, places: int = 24, lines: int = 200) -> dict:
    """{distance: how well the even pixels of line y - distance follow the odd ones beside them in line y}, for -ROWS, 0 and
    ROWS: the correlation of the changes from line to line, the middle of `places` pieces of the scan."""
    found = {-ROWS: [], 0: [], ROWS: []}
    if len(raw) < lines + 2 * ROWS:
        return dict.fromkeys(found, 0.0)
    for first in np.linspace(ROWS, len(raw) - lines - ROWS, places).astype(int):
        block = np.asarray(raw[first - ROWS : first + lines + ROWS, 2000:PIXELS - 2000, 1], dtype=np.float32)
        change = np.diff(block, axis=0)
        odd, even = change[:, 1::2], change[:, 0::2]
        middle = slice(ROWS, len(change) - ROWS)
        a = odd[middle] - odd[middle].mean()
        for d, values in found.items():
            b = even[ROWS - d : len(change) - ROWS - d]
            b = b - b.mean()
            size = float(np.sqrt((a * a).sum() * (b * b).sum()))
            values.append(float((a * b).sum()) / size if size else 0.0)
    return {d: float(np.median(v)) for d, v in found.items()}


def distance_of(raw: np.ndarray) -> tuple:
    """(distance, fits): the even pixels of a line come from the line `distance` before it."""
    found = fits(raw)
    return (-ROWS if found[-ROWS] > found[ROWS] + CLEAR else ROWS), found


def join(source: Path, out: Path, about: dict | None = None) -> dict:
    """`out` (pass.raw, its .json beside it) from the scan `source`: as many lines as the editor knows a pass at 7200 by."""
    width = session.shape(models.OF135I, DPI).line_pixels
    raw = stored.mapped(source)
    raw = raw[: len(raw) // (width * 3) * width * 3].reshape(-1, width, 3)
    lines, last = session.pass_lines(DPI), len(raw) - 1
    distance, found = distance_of(raw)
    with atomic.writing(out) as f:  # whole or not at all
        for y in range(0, lines, CHUNK):
            at = np.arange(y, min(y + CHUNK, lines))
            block = np.array(raw[np.clip(at, 0, last), :PIXELS])
            block[:, 0::2] = raw[np.clip(at - distance, 0, last), :PIXELS][:, 0::2]
            f.write(np.ascontiguousarray(block).tobytes())
    said = {"line_pixels": PIXELS, "dpi": DPI, "lines": lines, "row_distance": distance,
            "row_fits": {str(d): round(v, 4) for d, v in found.items()}, **(about or {})}
    out.with_suffix(".json").write_text(json.dumps(said, indent=1))
    return said

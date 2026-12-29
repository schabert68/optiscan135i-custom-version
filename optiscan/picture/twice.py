"""Two whole scans of the same strip made into one: each pixel the middle of the two, so the noise of the scanner is less by a
third (the square root of two), as at twice the exposure (docs/protocol/opticfilm-135i.md, the table of the noise at 1, 2 and 4).

The holder does not go twice quite alike: two scans of a 135i lay up to 3 lines of 3600 apart and wandered a few lines within a
frame. So the second is laid on the first by the grain and the detail of the film: how far off it lies, along and across, is
measured every STEP lines at three places across (phase correlation, to a part of a pixel) and the second is drawn at that
place, cubic. Where the two do not agree the first is taken alone. Needs numpy; nothing here talks to the scanner."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from optiscan.core import atomic, stored

from . import threads

STEP, TALL, WIDE = 384, 512, 1024  # lines between two measures; lines and pixels of the piece compared
REACH = 96       # lines or pixels: farther apart than this two scans never lay (6 at 7200 on record)
SURE = 7.0       # times the usual height of the correlation its peak must have
NEAR = 1.5       # lines and pixels the three places of a measure, and a measure and those beside it, may differ by
ACROSS = (0.24, 0.5, 0.76)  # where across the line the pieces lie: inside the window of the holder
BLOCK = 256
LEAST = 0.2      # of the strip: with less of it agreeing the scans are not made into one


def offset(a: np.ndarray, b: np.ndarray, reach: int = REACH) -> tuple:
    """(lines, pixels, sure): `a` at (y, x) shows what `b` shows at (y + lines, x + pixels). Pictures of one colour, alike in size."""
    def fine(p):  # what is finer than some 30 pixels, its ends faded out
        p = np.log(np.maximum(p.astype(np.float32), 200))
        p = p - p.mean()
        return p * np.hanning(p.shape[0])[:, None].astype(np.float32) * np.hanning(p.shape[1])[None].astype(np.float32)

    A, B = np.fft.rfft2(fine(a)), np.fft.rfft2(fine(b))
    fy, fx = np.fft.fftfreq(a.shape[0])[:, None], np.fft.rfftfreq(a.shape[1])[None]
    f = np.hypot(fy, fx)
    cross = np.conj(A) * B
    size = np.abs(cross)
    if not np.any(size):
        return 0.0, 0.0, 0.0
    weight = np.exp(-((f / 0.16) ** 2)) * (1 - np.exp(-((f / 0.03) ** 2)))  # the grain and the fine detail, not the light, not the noise of a pixel
    weight = np.where(np.abs(fy) < 2.5 / a.shape[0], 0, weight)  # the streaks of the sensor stand in the same pixels of both, whatever the film did
    peaks = np.fft.irfft2(cross / np.maximum(size, 1e-12) * weight, s=a.shape)
    rows = np.r_[-reach : reach + 1]
    near = peaks[np.ix_(rows, rows)]
    y, x = np.unravel_index(int(near.argmax()), near.shape)
    sure = float(near[y, x] / max(1e-12, peaks.std()))
    if not (0 < y < 2 * reach and 0 < x < 2 * reach):
        return 0.0, 0.0, 0.0
    part = lambda lo, at, hi: 0.5 * (lo - hi) / d if (d := lo - 2 * at + hi) < 0 else 0.0  # noqa: E731
    return (float(y - reach + part(near[y - 1, x], near[y, x], near[y + 1, x])), float(x - reach + part(near[y, x - 1], near[y, x], near[y, x + 1])), sure)


def measured(a, b) -> np.ndarray:
    """Every STEP lines (its middle line, lines off, pixels off) where the pieces across agree; `a`, `b`: passes (lines x width x 3)."""
    width, wide = a.shape[1], min(WIDE, a.shape[1])

    def at(y):
        found = []
        for share in ACROSS:
            x = min(width - wide, max(0, round(width * share - wide / 2)))
            one = offset(np.asarray(a[y : y + TALL, x : x + wide, 1]), np.asarray(b[y : y + TALL, x : x + wide, 1]))
            if one[2] >= SURE:
                found.append(one)
        if len(found) < 2:
            return None
        dy, dx = np.median([f[0] for f in found]), np.median([f[1] for f in found])
        return (y + TALL / 2, dy, dx) if sum(abs(f[0] - dy) <= NEAR and abs(f[1] - dx) <= NEAR for f in found) >= 2 else None

    lines = min(len(a), len(b))
    made = [m for m in threads.in_order(at, range(0, max(0, lines - TALL) + 1, STEP)) if m is not None]
    kept = []
    for i, m in enumerate(made):  # one that says other than those beside it is not believed
        beside = [o for o in made[max(0, i - 3) : i] + made[i + 1 : i + 4] if abs(o[0] - m[0]) <= 4 * STEP]
        if sum(abs(o[1] - m[1]) <= NEAR * max(1, abs(o[0] - m[0]) / STEP) and abs(o[2] - m[2]) <= NEAR * 2 for o in beside) >= min(2, len(made) - 1):
            kept.append(m)
    return np.array(kept, dtype=np.float64).reshape(-1, 3)


def _cubic(part):
    """The four weights (Catmull and Rom) of a place `part` (0..1) after the second of four samples."""
    t = np.asarray(part, np.float32)
    return np.stack([((2 - t) * t - 1) * t, (3 * t - 5) * t * t + 2, ((4 - 3 * t) * t + 1) * t, (t - 1) * t * t]) / 2


def average(first: Path, second: Path, out: Path, width: int, report=None) -> dict:
    """`out`: the two passes made into one, as many lines as the first. Returns {"share" (of the lines made of both), "lines",
    "pixels" (how far the second lay off, the most), "gain"}. ValueError when they do not lie on each other: then nothing is written."""
    a = stored.mapped(first).reshape(-1, width, 3)
    b = stored.mapped(second).reshape(-1, width, 3)
    found = measured(a, b)
    if len(found) * STEP < LEAST * len(a):
        raise ValueError("the two scans do not lie on each other")
    lines = np.arange(len(a), dtype=np.float64)
    dy, dx = np.interp(lines, found[:, 0], found[:, 1]), np.interp(lines, found[:, 0], found[:, 2])
    far = np.abs(lines[:, None] - found[:, 0][np.clip(np.searchsorted(found[:, 0], lines)[:, None] + np.array([-1, 0]), 0, len(found) - 1)]).min(1)
    both = np.clip((2.5 * STEP - far) / STEP, 0, 1).astype(np.float32) / 2  # the share of the second: fades out where nothing was measured
    every, middle = found[:, 0].astype(int), slice(width // 5, width - width // 5, 7)
    level = [np.median([a[y, middle, c].mean() / max(1.0, b[int(np.clip(round(y + o), 0, len(b) - 1)), middle, c].mean()) for y, o in zip(every, found[:, 1])]) for c in range(3)]
    gain = np.clip(np.array(level, np.float32), 0.95, 1.05)  # the light of two scans differs by a per cent

    def block(y0):
        y1 = min(len(a), y0 + BLOCK)
        one, share = np.asarray(a[y0:y1]), both[y0:y1]
        if not share.any():
            return one
        at = np.arange(y0, y1) + dy[y0:y1]
        lo, w = np.floor(at).astype(np.int64), _cubic(at - np.floor(at))
        two = np.zeros(one.shape, np.float32)
        for k in range(4):
            two += b[np.clip(lo + k - 1, 0, len(b) - 1)].astype(np.float32) * w[k][:, None, None]
        aside = float(dx[y0:y1].mean())
        if abs(aside) > 0.1:
            base, w = int(np.floor(aside)), _cubic(aside - np.floor(aside))
            columns = np.arange(width) + base
            two = sum(two[:, np.clip(columns + k - 1, 0, width - 1)] * w[k] for k in range(4))
        s = share[:, None, None]
        mixed = np.clip(np.rint(one * (1 - s) + two * gain * s), 0, 65535).astype("<u2")
        mixed[one == 65535] = 65535  # cut off in the first: not known by the middle of the two either
        return mixed

    with atomic.writing(out) as f:
        for i, done in enumerate(threads.in_order(block, range(0, len(a), BLOCK))):
            f.write(np.ascontiguousarray(done).tobytes())
            if report:
                report(min(1.0, (i + 1) * BLOCK / len(a)))
    said = {"share": round(float((both > 0.25).mean()), 3), "lines": round(float(np.abs(found[:, 1]).max()), 1), "pixels": round(float(np.abs(found[:, 2]).max()), 1),
            "gain": [round(float(g), 4) for g in gain]}
    return said


def note(path: Path, said: dict) -> None:
    """What was done, into the .json beside the pass."""
    try:
        about = json.loads(path.read_text())
    except (OSError, ValueError):
        about = {}
    atomic.write(path, json.dumps({**about, "scans": 2, "second": said}, indent=1))

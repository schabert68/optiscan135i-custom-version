"""What the film of a preview looks like: a colour negative, a black and white negative or a slide.

A colour negative has an orange base: in its brightest parts green is some 0.4 of red and blue some 0.25. A slide is
clear there, and all three are near each other; so they are in black and white film, which has no colour anywhere.
Measured on one owner's scans of a 135i, 2026-12-31 (green, blue over red in the brightest hundredth; colour):
colour negatives 0.38 0.24 and 0.40 0.27; slides 0.87 0.76, 0.89 0.69, 0.93 0.86 and 0.94 0.89, colour 0.09 to 0.25;
black and white 0.99 1.17, colour 0.01. The answer is a hint for the person; nothing is scanned or developed by it."""
from __future__ import annotations

import numpy as np

STEP = 12           # pixels and 1 line: the preview has 300 lines per inch and 3600 pixels
CLEAR = (0.65, 0.5)   # green and blue over red in the brightest parts: above both the base is not orange
ORANGE = (0.55, 0.4)  # below both it is
COLOUR = 0.04       # density: how far the colours lie from grey in three quarters of the picture; below it there is none
LEAST_LIGHT = 1000  # of 65535: a frame darker than that in its brightest parts says nothing
AGREE = 0.6         # the share of the frames that must say the same


def frame(picture: np.ndarray) -> str | None:
    """Of one frame (lines, pixels, 3)."""
    s = np.asarray(picture, np.float32).reshape(-1, 3)
    grey = s.mean(1)
    if len(s) < 200:
        return None
    red, green, blue = s[grey >= np.percentile(grey, 99)].mean(0)
    if red < LEAST_LIGHT:
        return None
    ratios = green / red, blue / red
    if ratios[0] < ORANGE[0] and ratios[1] < ORANGE[1]:
        return "colour"
    # the middle too: open light beside a negative (the end of the film) is clear, its film is not
    if ratios[0] < CLEAR[0] or ratios[1] < CLEAR[1] or float(np.median(s[:, 2] / np.maximum(s[:, 0], 1))) < 0.35:
        return None
    r = np.log10(np.maximum(s[grey >= np.percentile(grey, 10)], 20))
    away = r - r.mean(1, keepdims=True)
    away -= np.median(away, axis=0)
    return "positive" if float(np.percentile(np.abs(away).max(1), 75)) > COLOUR else "bw"


def of(data: np.ndarray, windows, width: int) -> str | None:
    """Of a preview (16-bit numbers, lines of `width` pixels of three colours) by its frames `windows`
    [(first line, last, first pixel, last)]; None when they do not agree or say nothing."""
    lines = np.asarray(data)[: len(data) // (3 * width) * 3 * width].reshape(-1, width, 3)
    said = []
    for a, b, x0, x1 in windows:
        part = lines[a:b, x0:x1]
        n = part.shape[1] // STEP * STEP
        if len(part) and n:
            said.append(frame(part[:, :n].reshape(len(part), n // STEP, STEP, 3).mean(2)))
    known = [v for v in said if v]
    best = max(set(known), key=known.count, default=None)
    return best if best and known.count(best) >= AGREE * len(said) else None

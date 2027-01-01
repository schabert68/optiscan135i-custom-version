"""Whether two previews show the same strip of film.

Frames scanned after an Eject add to the strip scanned so far (Station._strip_root), for a holder that is put back. A holder
with other film in it, and New strip not pressed, was taken for the same: its frames were developed by the numbers of the film
before (an owner's white house by the white of four slides of a dusk harbour, 2027-01-01). So the pictures are compared."""
from __future__ import annotations

from pathlib import Path

import numpy as np

from optiscan.film import framefind, frames

DPI = 300
LINES, PIXELS = 6, 48       # of a preview to one of the small pictures compared: 0.5 mm and 0.34 mm
REACH = 8, 4                # of those: how far the film may lie from where it lay, 4 mm along and 1.3 mm across
INSET = 4                   # of those: the edge of the holder, left out
PLAIN = 0.02                # density: a picture evener than that shows nothing to know it by
ALIKE = 0.8                 # correlation: two pictures of different things reach 0.6 with luck, the same one 0.95


def small(folder: Path) -> tuple | None:
    """(density of the green of a preview made small, the windows of its frames in it); None for a pass that is no preview."""
    path = Path(folder) / "pass.raw"
    data = np.fromfile(path, "<u2")
    data = data[: len(data) // (frames.WIDTH * 3) * frames.WIDTH * 3].reshape(-1, frames.WIDTH, 3)
    if not 2000 < len(data) < 4000:
        return None
    windows, _ = framefind.frame_windows(frames.words(memoryview(np.ascontiguousarray(data)).cast("B")), DPI, negative=False)
    n, w = len(data) // LINES, frames.WIDTH // PIXELS
    green = data[: n * LINES, ::4, 1].reshape(n, LINES, w, PIXELS // 4).mean(axis=(1, 3), dtype=np.float32)
    return np.log10(np.maximum(green, 30)), [(a // LINES, b // LINES, x // PIXELS, y // PIXELS) for a, b, x, y in windows]


def alike(new: tuple, old: np.ndarray) -> bool:
    """Whether most of the pictures of the preview `new` (small) are in `old` at their places; also when none of them shows anything."""
    picture, windows = new
    said = []
    for a, b, x0, x1 in windows:
        a, b, x0, x1 = a + INSET, b - INSET, x0 + INSET, x1 - INSET
        part = picture[max(a, 0) : b, max(x0, 0) : x1]
        if min(part.shape, default=0) < 10 or part.std() < PLAIN:
            continue
        p, best = (part - part.mean()) / part.std(), -1.0
        for dy in range(-REACH[0], REACH[0] + 1):
            for dx in range(-REACH[1], REACH[1] + 1):
                if a + dy < 0 or x0 + dx < 0:
                    continue
                q = old[a + dy : b + dy, x0 + dx : x1 + dx]
                if q.shape == p.shape and q.std() > 1e-6:
                    best = max(best, float((p * (q - q.mean())).mean() / q.std()))
        said.append(best >= ALIKE)
    return sum(said) * 2 > len(said) if said else True


def same(new: Path, old: Path) -> bool:
    """Whether the preview `new` shows the film of the preview `old`. True when it cannot be told: as it always was."""
    try:
        a, b = small(new), small(old)
        return True if a is None or b is None else alike(a, b[0])
    except (OSError, ValueError, IndexError):
        return True

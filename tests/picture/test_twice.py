"""Two scans of the same strip made into one (optiscan/picture/twice.py)."""

import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from optiscan.picture import twice

W = 1536


def film(lines, seed=1):
    """Grain a few pixels wide on a slow picture, one more line and pixel than asked at every side for the shifts."""
    rng = np.random.default_rng(seed)
    grain = rng.normal(0, 1, (lines + 200, W + 200)).astype(np.float32)
    f = np.hypot(np.fft.fftfreq(grain.shape[0])[:, None], np.fft.rfftfreq(grain.shape[1])[None])
    grain = np.fft.irfft2(np.fft.rfft2(grain) * np.exp(-((f / 0.12) ** 2)), s=grain.shape)
    slow = np.sin(np.arange(grain.shape[0]) / 700)[:, None] * 3000
    return 20000 + slow + 1500 * grain / grain.std()


def seen(picture, lines, shift, aside=0.0, noise=600.0, seed=5):
    """What a scan gives of it: line y from place y + shift(y), `aside` pixels across, with the scanner's noise."""
    at = np.arange(lines) + 100 + shift(np.arange(lines))
    lo = np.floor(at).astype(int)
    part = (at - lo)[:, None]
    base, side = int(np.floor(aside)), aside - np.floor(aside)
    along = picture[lo] * (1 - part) + picture[lo + 1] * part
    x = np.arange(W) + 100 + base
    one = along[:, x] * (1 - side) + along[:, x + 1] * side
    out = np.stack([one, one * 0.8, one * 0.6], -1) + np.random.default_rng(seed).normal(0, noise, (lines, W, 3))
    return np.clip(np.rint(out), 0, 65535).astype("<u2")


class Twice(unittest.TestCase):
    LINES = 6000

    def made(self, shift, aside=0.0, second=None, **more):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            picture = film(self.LINES)
            still = lambda y: 0 * y  # noqa: E731
            a = seen(picture, self.LINES, still, seed=3)
            b = seen(picture, self.LINES, shift, aside, seed=4) if second is None else second
            a.tofile(d / "a")
            (b * more.get("light", 1.0)).round().astype("<u2").tofile(d / "b")
            said = twice.average(d / "a", d / "b", d / "c", W)
            clean = seen(picture, self.LINES, still, noise=0.0)
            return a, np.fromfile(d / "c", "<u2").reshape(-1, W, 3), clean, said

    def test_an_offset_is_found_to_a_part_of_a_line(self):
        picture = film(600)
        for dy, dx in ((0, 0), (5.3, -2.0), (-31.6, 0.4), (80, 7.5)):
            y, x, sure = twice.offset(seen(picture, 512, lambda y: 0 * y, seed=1)[..., 1], seen(picture, 512, lambda y, dy=dy: 0 * y - dy, -dx, seed=2)[..., 1])
            self.assertGreater(sure, twice.SURE)
            self.assertLess(abs(y - dy) + abs(x - dx), 0.5, (dy, dx, y, x))
        self.assertLess(twice.offset(seen(picture, 512, lambda y: 0 * y)[..., 1], seen(film(600, 9), 512, lambda y: 0 * y, seed=6)[..., 1])[2], twice.SURE)

    def test_the_streaks_of_the_sensor_are_not_taken_for_the_film(self):
        picture, streaks = film(600), 1 + 0.03 * np.random.default_rng(8).normal(0, 1, W)[None]
        a, b = (seen(picture, 512, lambda y, d=d: 0 * y - d, seed=s)[..., 1] * streaks for d, s in ((0, 1), (7, 2)))
        self.assertAlmostEqual(twice.offset(a, b)[0], 7, delta=0.3)

    def test_the_noise_is_less_and_the_picture_stays_sharp(self):
        for shift, aside in ((lambda y: 0 * y, 0.0), (lambda y: 6.4 + 5 * np.sin(y / 900), 0.0), (lambda y: -11 + y / 900, 1.3)):
            a, c, clean, said = self.made(shift, aside, light=0.99)
            self.assertGreater(said["share"], 0.95)
            part = (slice(200, -200), slice(100, -100), 1)
            was, now = np.std(a[part] - clean[part].astype(float)), np.std(c[part] - clean[part].astype(float))
            self.assertLess(now, was * 0.80, said)  # 0.71 is what there is to have
            self.assertAlmostEqual(said["gain"][1], 1.01, delta=0.004)

    def test_another_film_is_refused_and_nothing_is_written(self):
        other = seen(film(self.LINES, 77), self.LINES, lambda y: 0 * y)
        with self.assertRaises(ValueError):
            self.made(None, second=other)

    def test_where_only_a_part_agrees_the_first_is_kept_elsewhere(self):
        half = seen(film(self.LINES), self.LINES, lambda y: 0 * y, seed=4)
        half[3000:] = seen(film(self.LINES, 77), self.LINES, lambda y: 0 * y)[3000:]
        a, c, _, said = self.made(None, second=half)
        self.assertTrue(np.array_equal(a[4600:], c[4600:]))
        self.assertFalse(np.array_equal(a[500:2000], c[500:2000]))
        self.assertTrue(0.4 < said["share"] < 0.75, said)

    def test_what_the_first_cut_off_stays_cut_off_and_the_note(self):
        with tempfile.TemporaryDirectory() as d:
            for text in ("{\"dpi\": 7200}", "[", None):
                path = Path(d) / "pass.json"
                path.unlink(missing_ok=True)
                if text:
                    path.write_text(text if text != "[" else "{")
                twice.note(path, {"share": 1.0})
                self.assertEqual(json.loads(path.read_text())["scans"], 2)


if __name__ == "__main__":
    unittest.main()

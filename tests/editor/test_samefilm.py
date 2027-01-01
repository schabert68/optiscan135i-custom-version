"""A preview of other film starts a new strip by itself (app/scanning/samefilm.py)."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from app.scanning import samefilm, scanner
    from optiscan.film import frames
    from optiscan.plustek.chip import session


@unittest.skipIf(np is None, "numpy")
class SameFilm(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.scans = Path(tmp.name)

    def preview(self, name, seed, late=0, light=1.0, plain=False):
        g, lines = np.random.default_rng(seed), session.pass_lines(300)
        data = np.full((lines, frames.WIDTH, 3), 60, "<u2")
        a, b = frames.ACROSS
        for i, w in enumerate(frames.WINDOWS):
            first, last = (round(v * 300 / frames.DPI) + late for v in w)
            picture = 10 ** -np.kron(g.uniform(0.1, 1.5, (12, 9)), np.ones((40, 420)))[: last - first, : b - a]
            full = np.full((last - first, b - a), 0.3)
            full[: picture.shape[0], : picture.shape[1]] = 0.3 if plain else picture
            noise = np.random.default_rng(seed + 99 + late).normal(0, 60, full.shape)
            data[first:last, a:b] = np.clip(full * 50000 * light + noise, 0, 65535)[..., None]
        (self.scans / name).mkdir()
        data.tofile(self.scans / name / "pass.raw")
        return self.scans / name

    def test_the_same_strip_put_back_and_another_one(self):
        first = self.preview("a", 1)
        self.assertTrue(samefilm.same(self.preview("b", 1, late=20, light=0.8), first))  # 1.7 mm further in, and darker
        self.assertFalse(samefilm.same(self.preview("c", 2), first))

    def test_what_cannot_be_told_is_the_same_as_before(self):
        first = self.preview("a", 1)
        self.assertTrue(samefilm.same(self.preview("b", 1, plain=True), first))
        self.assertTrue(samefilm.same(first, self.scans / "gone"))

    def test_the_station_forgets_the_strip_before(self):
        station = scanner.Station.__new__(scanner.Station)
        station._lock, station.scans, station._logged = scanner.threading.RLock(), self.scans, mock.Mock()
        self.preview("a", 1)
        for name, seed, want in (("b", 1, "a"), ("c", 2, None)):
            station._strip_root, station._previewed, station._scanned = "a", {("a", 3600, 5184): "x"}, {3600: [1]}
            station._other_film(self.preview(name, seed))
            self.assertEqual(station._strip_root, want)
            self.assertEqual(bool(station._previewed), bool(want))


if __name__ == "__main__":
    unittest.main()

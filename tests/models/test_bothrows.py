"""The whole strip at 7200 dpi on a 135i through the driver the editor calls (Driver135i.scan), against the recording of such a scan
by a program that works, and its two rows joined (optiscan/plustek/model135i/bothrows.py)."""

import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

from optiscan.film import frames
from optiscan.plustek import driver, models
from optiscan.plustek.chip import session
from optiscan.plustek.driver import ScanOptions
from optiscan.plustek.model135i import bothrows, driver135i
from tests.models.test_135i_second import AFTER_SCAN, LOADED, THIRD, Standing, at_scan, picture, third

WIDTH = session.shape(models.OF135I, 7200).line_pixels
ASKED = ScanOptions(exposure=1, dpi=7200, sensor_speed=1, average=False)


def film(lines: int, seed: int = 3) -> np.ndarray:
    """A film with grain, finer than a line, as a scan would have it with the rows together."""
    random = np.random.default_rng(seed)
    grain = random.normal(0, 1, (lines, WIDTH // 2)).repeat(2, axis=1) + random.normal(0, 0.7, (lines, WIDTH))
    return np.clip(20000 + 2500 * grain, 0, 65535).astype("<u2")[..., None].repeat(3, axis=2)


def as_read(picture_: np.ndarray, distance: int) -> np.ndarray:
    """What the scanner gives of it: the even pixels of the picture's line y on line y - distance."""
    raw = picture_.copy()
    raw[:, 0::2] = picture_[np.clip(np.arange(len(raw)) + distance, 0, len(raw) - 1)][:, 0::2]
    return raw


class Join(unittest.TestCase):
    LINES = 900

    def test_the_rows_come_to_the_same_line_whichever_is_the_early_one(self):
        whole = film(self.LINES)
        for distance in (4, -4):
            with self.subTest(distance), tempfile.TemporaryDirectory() as d, mock.patch.object(session, "pass_lines", return_value=self.LINES - 4):
                source, out = Path(d) / "raw", Path(d) / "pass.raw"
                as_read(whole, distance).tofile(source)
                said = bothrows.join(source, out)
                self.assertEqual((said["row_distance"], said["lines"], said["line_pixels"]), (distance, self.LINES - 4, 10368))
                got = np.fromfile(out, "<u2").reshape(-1, 10368, 3)
                self.assertTrue(np.array_equal(got[8:-8], whole[8 : self.LINES - 12, :10368]))
                self.assertEqual(frames.pass_width(out), 10368)

    def test_where_the_film_shows_nothing_it_is_as_on_the_135(self):
        self.assertEqual(bothrows.distance_of(np.full((900, WIDTH, 3), 30000, "<u2"))[0], 4)


class Scan(unittest.TestCase):
    def made(self, regs, io=None, folder=None):
        standing = Standing(regs, io=io) if io is not None else Standing(regs)
        d = driver135i.Driver135i.over(standing, sleep=getattr(io, "sleep", lambda s: None), clock=getattr(io, "clock", lambda: 0.0))
        d.log_dir = Path(folder) / "logs"
        return standing, d

    @third
    def test_every_transfer_is_that_of_the_recording(self):
        """The trace refuses any write that is not the next one of the scan as it was recorded."""
        with tempfile.TemporaryDirectory() as folder:
            io = at_scan(THIRD["top"], 0)
            io.image_data = picture(session.shape(models.OF135I, 7200))
            _, d = self.made(LOADED, io, folder)
            got, told = [0], []
            d._report = lambda e: told.append(e["event"]) if not told or told[-1] != e["event"] else None
            r = d.scan(Path(folder) / "s", ASKED, on_data=lambda data: got.__setitem__(0, got[0] + len(data)), average=False)
            size = session.pass_lines(7200) * 10368 * 6
            self.assertEqual((r["lines"], got[0], (Path(folder) / "s/pass.raw").stat().st_size), (session.pass_lines(7200), size, size))
            self.assertFalse((Path(folder) / "s/as-scanned/pass.raw").exists())
            self.assertEqual((told[0], told[-1]), ("begin", "develop"))

    @third
    def test_a_fault_of_the_live_picture_does_not_end_the_scan(self):
        def broken(data):
            raise RuntimeError("the page is gone")

        with tempfile.TemporaryDirectory() as folder, mock.patch("sys.stderr"):
            io = at_scan(THIRD["top"], 0)
            io.image_data = picture(session.shape(models.OF135I, 7200))
            _, d = self.made(LOADED, io, folder)
            self.assertEqual(d.scan(Path(folder) / "s", ASKED, on_data=broken, average=False)["lines"], session.pass_lines(7200))

    def test_a_scan_that_is_not_whole_is_not_taken_for_one(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch("optiscan.plustek.model135i.of135i.Run.scan", return_value={"lines": 70000, "of_lines": 72441}):
            _, d = self.made(LOADED, None, folder)
            with self.assertRaises(driver.Refused) as refused:
                d.scan(Path(folder) / "s", ASKED, average=False)
            self.assertIn("70000 of 72441", str(refused.exception))
            self.assertFalse((Path(folder) / "s/pass.raw").exists())

    @third
    def test_a_stop_brings_the_holder_home_and_leaves_no_part(self):
        with tempfile.TemporaryDirectory() as folder:
            _, d = self.made(LOADED, None, folder)
            stopped = {"cancelled": "ended at the person's wish", "lines": 5000, "of_lines": 72441}
            with mock.patch("optiscan.plustek.model135i.of135i.Run.scan", return_value=stopped):
                with self.assertRaises(driver.Stopped) as e:
                    d.scan(Path(folder) / "s", ASKED, average=False)
            self.assertTrue(e.exception.cancelled and e.exception.home)

    def test_only_straight_after_a_load_and_only_as_it_was_recorded(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(driver135i, "room_problem", return_value=None):
            for regs, options, words in ((AFTER_SCAN, ASKED, "before any Preview"), (LOADED, ASKED._replace(dpi=4500), "Preview, then the frames"),
                                         (LOADED, ASKED._replace(exposure=2), "Preview, then the frames")):
                _, d = self.made(regs, None, folder)
                with self.assertRaises(driver.Refused) as refused:
                    d.scan(Path(folder) / "s", options, average=False)
                self.assertIn(words, str(refused.exception))
            self.assertFalse((Path(folder) / "s").exists())
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(driver135i, "room_problem", return_value="not enough room on the disk"):
            _, d = self.made(LOADED, None, folder)
            with self.assertRaises(driver.Refused) as refused:
                d.scan(Path(folder) / "s", ASKED, average=False)
            self.assertEqual(refused.exception.kind, "disk")


if __name__ == "__main__":
    unittest.main()

"""After a 135i's whole scan at 7200 (Driver135i.scan): the same scan once more, and the pass by the infrared light
(app/scanning/wholeinfrared.py), on the made-up 135i of test_driver135i.py; and what the scanner's registers are when they begin,
against the same begun after a scan at 3600, which ran on a real one."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

from app.scanning import wholeinfrared
from optiscan.film import frames
from optiscan.picture import infrared
from optiscan.plustek import driver, models
from optiscan.plustek.chip import session
from optiscan.plustek.driver import ScanOptions
from optiscan.plustek.model135i import bothrows, of135i
from optiscan.plustek.model135i.driver135i import Driver135i
from tests.models.test_driver135i import Unit

ASKED = ScanOptions(exposure=1, dpi=7200, sensor_speed=1, average=False)


class At7200(Unit):
    """The unit with lines of both rows, few of their bytes made anew."""

    def __init__(self):
        super().__init__()
        self.begun_with = []  # the registers at the start of every pass

    def start(self):
        if self.regs[0x01] & 0x01 and self.regs[0x02] & 0x10:
            self.begun_with.append(dict(self.regs))
        super().start()

    def status(self):
        s = super().status()  # f1 on the way home, as every recording of a whole scan reads it
        return s | 0x20 if self.returning and not self.cut else s

    def bulk_in(self, length, timeout_ms=None):
        if self.regs[0x02] & 0x10 and self.three(0x85) - self.three(0x82) > 5256:
            n = length // (10512 * 6)
            self.read_lines, self.data = self.read_lines + n, self.data - length
            self.place = self.begun + self.each * self.read_lines
            if not self.data and self.regs[0x02] & 0x20:
                self.returning = 3
            return bytes(length)
        if not self.regs[0x02] & 0x10 and length == 10368 * 6:  # the line of both rows among the five shots
            self.shots, self.data = self.shots + 1, self.data - length
            return np.full((10368, 3), (40000, 41000, 42000), "<u2").tobytes()
        return super().bulk_in(length, timeout_ms)


class Rows:
    """In place of the joining of the rows, which has tests of its own: a small file."""

    @staticmethod
    def join(source, out, about=None):
        out.write_bytes(b"x")
        return {"lines": session.pass_lines(7200)}


class AfterAWholeScan(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        for p in (mock.patch.object(bothrows, "join", Rows.join), mock.patch.object(of135i.Run, "split", False)):
            p.start()
            self.addCleanup(p.stop)
        self.assertNotIn(models.TRIAL_VARIABLE, os.environ)  # only what is released

    def loaded(self):
        io = At7200()
        d = Driver135i.over(io, sleep=io.sleep, clock=io.clock)
        d._adopt()
        d.log_dir = self.folder / "logs"
        d.start()
        io.hand = lambda unit: (unit.push(), setattr(unit, "hand", None))
        d.load(60)
        self.assertEqual(d.stage()["stage"], "loaded")
        return io, d

    def test_a_second_scan_and_the_infrared_after_it(self):
        io, d = self.loaded()
        d.scan(self.folder / "a", ASKED, average=False)
        self.assertEqual(d.stage()["stage"], "after_pass")
        with self.assertRaises(driver.Refused):  # not taken for a first one
            d.scan(self.folder / "x", ASKED, average=False)
        d.scan(self.folder / "b", ASKED._replace(after_pass=True), average=False, again=True)
        first, second = io.passes
        self.assertEqual({k: v for k, v in first.items() if k != "n"}, {k: v for k, v in second.items() if k != "n"})
        a, b = io.begun_with
        self.assertEqual({r for r in a.keys() | b.keys() if a.get(r) != b.get(r)}, set(), "the second pass begins with other registers than the first")
        told = []
        made = wholeinfrared.scan(d, self.folder / "ir", 1800, lambda what, lines: told.append(what))
        self.assertEqual(told, ["preview", "infrared"])
        self.assertEqual((d.stage()["stage"], d.strip_open, d.infrared_separate, round(io.where())), ("after_pass", False, False, 0))
        light = io.passes[-1]
        self.assertEqual((light["lamp"], light["infrared"], light["reverse"], light["lines"]), (False, True, True, made["lines"]))
        self.assertEqual(made["path"].stat().st_size, made["lines"] * session.LINE_BYTES)
        d.eject()
        self.assertEqual(d.stage()["holder"], True)

    def test_nothing_of_the_7200_is_left_in_the_registers_of_the_passes_after_it(self):
        """The preview and the infrared pass begin with the registers they have after a scan at 3600: those ran on a real 135i."""
        seen = {}
        for dpi in (3600, 7200):
            io, d = self.loaded()
            if dpi == 7200:
                d.scan(self.folder / "whole", ASKED, average=False)
            else:
                of135i.Run(io, self.folder / "plain", io.sleep, io.clock, say=lambda t: None).scan(3600)
            n = len(io.begun_with)
            seen[f"own {dpi}"] = io.begun_with[-1]
            wholeinfrared.scan(d, self.folder / f"ir{dpi}", 1800)
            seen[dpi] = io.begun_with[n:]
        self.assertEqual(len(seen[3600]), 2)
        self.assertNotEqual(seen["own 3600"], seen["own 7200"])  # the comparison has something to find
        for name, one, other in zip(("preview", "infrared"), seen[3600], seen[7200]):
            differ = {f"{r:03x}": (one.get(r), other.get(r)) for r in sorted(one.keys() | other.keys()) if one.get(r) != other.get(r)}
            self.assertEqual(differ, {}, name)

    def test_the_second_scan_only_after_a_whole_one(self):
        _, d = self.loaded()
        with self.assertRaises(driver.Refused):
            d.scan(self.folder / "b", ASKED, average=False, again=True)

    def test_whatever_goes_wrong_the_holder_comes_home(self):
        io, d = self.loaded()
        d.scan(self.folder / "a", ASKED, average=False)
        with mock.patch.object(d, "strip_frames", side_effect=driver.Refused("no")):
            with self.assertRaises(driver.Refused):
                wholeinfrared.scan(d, self.folder / "ir", 1800)
        self.assertEqual((d.strip_open, round(io.where()), d.infrared_separate), (False, 0, False))

    def test_a_stop_in_the_quick_pass_and_in_the_infrared_one(self):
        for which in ("preview", "infrared"):
            io, d = self.loaded()
            d.scan(self.folder / f"a{which}", ASKED, average=False)

            def told(what, lines, which=which, io=io, d=d):
                if what == which:
                    io.at_pass = lambda unit: d.cancel()
            with self.assertRaises(driver.Stopped):
                wholeinfrared.scan(d, self.folder / f"ir{which}", 1800, told)
            d.reset_cancel() if hasattr(d, "reset_cancel") else None
            self.assertEqual((d.strip_open, round(io.where())), (False, 0), which)

    def test_no_room_and_nothing_is_sent(self):
        io, d = self.loaded()
        d.scan(self.folder / "a", ASKED, average=False)
        n = len(io.log)
        with mock.patch.object(wholeinfrared, "room_problem", return_value="not enough room on the disk"), self.assertRaises(driver.Refused):
            wholeinfrared.scan(d, self.folder / "ir", 1800)
        self.assertEqual(len(io.log), n)


class HalfTheSize(unittest.TestCase):
    def test_a_pass_at_7200_read_at_3600(self):
        a = np.random.default_rng(1).integers(0, 65535, (41, 60, 3), "<u2")
        h = infrared.Halved(a)
        self.assertEqual(h.shape, (20, 30, 3))
        want = (a[:40].reshape(20, 2, 30, 2, 3).astype(np.uint32).sum((1, 3)) + 2) >> 2
        self.assertTrue(np.array_equal(h[3:17, 4:20, 1], want[3:17, 4:20, 1]))
        self.assertTrue(np.array_equal(infrared.halved(a, 18, 24)[:, :, 2], want[[18, 19, 19, 19, 19, 19], :, 2]))
        self.assertEqual(h[5:5, 0:3, 0].size, 0)

    def test_the_stored_picture_is_known_by_its_size(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / infrared.FILE).write_bytes(bytes(10 * 5184 * 2))
            self.assertTrue(infrared.half_of(infrared.stored(d, 10368, 20), 10368))
            self.assertFalse(infrared.half_of(infrared.stored(d, 5184, 10), 5184))
            self.assertIsNone(infrared.stored(d, 10368, 22))
        self.assertEqual((session.pass_lines(7200) + 1) // 2, session.pass_lines(3600))  # what join_infrared writes is what stored takes

    def test_a_piece_of_the_infrared_is_that_of_the_whole_picture(self):
        rng = np.random.default_rng(2)
        for dpi, per in ((3600, 1), (1800, 2), (1200, 3)):
            sent = rng.integers(0, 65535, (300, 40, 3), "<u2")
            made = {"dpi": dpi, "first_line": 50}
            whole = infrared.of_pass(sent, frames.shift(dpi), per, backward=True)
            for a, b in ((0, 120), (51, 200), (50 + 150 * per, 80 + 300 * per)):
                want = whole[np.clip(np.arange(a, b) - 50, 0, len(whole) - 1)]
                self.assertTrue(np.array_equal(wholeinfrared.light(sent, made, a, b), want), (dpi, a))

    def test_the_pieces_cover_every_window(self):
        parts = wholeinfrared.pieces()
        self.assertEqual(len(parts), 6)
        for (a, b), (x, y) in zip(parts, frames.WINDOWS):
            self.assertTrue(a < x < y < b)
        self.assertLess(parts[-1][1] + 24, session.pass_lines(3600))


if __name__ == "__main__":
    unittest.main()

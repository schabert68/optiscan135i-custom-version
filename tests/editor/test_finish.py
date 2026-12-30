"""What is done to a frame at the end (app/scans/finish.py): straightened, cut to a shape, its file named, the photograph's
details written in, the contact sheet; and that a frame without any of it is written as it always was."""

import io
import json
import unittest
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image

from app.scans import exports, finish
from tests.editor.test_exportopts import Served

NASTY = '</script>"&<x> \u0000\n../../etc Se\u00e1n \u65e5\u672c'


class Pictures(unittest.TestCase):
    def test_the_piece_lies_wholly_in_the_turned_frame(self):
        for size in ((5100, 3400), (3400, 5100), (1000, 1000), (640, 20)):
            for angle in (-15, -3.3, 0, 0.1, 7, 15):
                for shape in finish.SHAPES:
                    for x, y in ((0, 0), (1, -1), (-1, 1)):
                        f = {"angle": angle, "shape": shape, "x": x, "y": y}
                        w, h, cx, cy, a = finish.cut_of(*size, f)
                        c, s = np.cos(a), np.sin(a)
                        for u, v in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
                            px, py = c * u + s * v + cx, -s * u + c * v + cy
                            self.assertTrue(-0.51 <= px <= size[0] + 0.51 and -0.51 <= py <= size[1] + 0.51, (size, f, px, py))

    def test_shapes_follow_the_way_the_frame_lies(self):
        self.assertEqual(finish.size_of(6000, 4000, {"shape": "1:1"}), (4000, 4000))
        self.assertEqual(finish.size_of(6000, 3600, {"shape": "3:2"}), (5400, 3600))
        self.assertEqual(finish.size_of(3600, 6000, {"shape": "3:2"}), (3600, 5400))
        self.assertEqual(finish.size_of(6000, 3600, {}), (6000, 3600))

    def test_a_cut_alone_keeps_the_pixels_and_moves_as_told(self):
        a = np.random.default_rng(1).integers(0, 65535, (40, 90, 3), "<u2")
        self.assertIs(finish.finished(a, {"caption": "x"}), a)
        for x, left in ((-1, 0), (0, 25), (1, 50)):
            self.assertTrue(np.array_equal(finish.finished(a, {"shape": "1:1", "x": x}), a[:, left : left + 40]))

    def test_a_sloping_line_is_made_level_and_no_edge_goes_black(self):
        for kind, top in (("<u2", 60000), (np.uint8, 250)):
            h, w = 400, 600
            yy, xx = np.mgrid[0:h, 0:w]
            slope = np.tan(np.radians(4))  # the horizon rises to the right: turned clockwise it is level
            a = np.where(yy > h / 2 - (xx - w / 2) * slope, top, top // 2).astype(kind)[..., None].repeat(3, 2)
            out = finish.finished(a, {"angle": 4.0})
            edge = (out[..., 0] > top * 0.75).argmax(0)
            self.assertLessEqual(np.ptp(edge), 1)
            self.assertGreater(out.min(), top // 2 * 0.8)
            self.assertAlmostEqual(out.shape[1] / out.shape[0], 1.5, 1)


class Words(unittest.TestCase):
    def test_names(self):
        words = {"name": "Kip burn", "scan": "20261229-101500", "frame": 3, "film": "Ektar 100", "date": "2026-10"}
        for pattern, want in (("{name}_{film}_{frame}", "Kip burn_Ektar 100_3"), ("{name}", "Kip burn-3"), ("{name} {camera} {frame}", "Kip burn 3"),
                              ("{camera}", "3"), ("../../{name}/{frame}", "Kip burn-3"), ("a:b*{frame}", "a-b-3"), ("...", "3"),
                              ("{kodak}_{mountains}_{001}", "kodak_mountains_001-3"), ("{ Name }{", "Kip burn-3"), ("a}b{{frame}}", "ab3"), ("{}", "3")):
            self.assertEqual(finish.file_name(finish.clean_pattern(pattern), words), want, pattern)
        self.assertEqual(finish.file_name("{name}-{frame}", {**words, "name": "{frame}/../x"}), "{frame}-..-x-3")
        self.assertEqual(finish.file_name("con", {"frame": 1}), "con-1")
        self.assertLessEqual(len(finish.file_name("{name}", {"name": "\u65e5" * 300, "frame": 12}).encode()), finish.NAME_BYTES)
        self.assertTrue(finish.file_name("{name}", {"name": "\u65e5" * 300, "frame": 12}).endswith("-12"))
        for bad in ("x" * 200, 5, ["{frame}"]):
            with self.assertRaises(ValueError):
                finish.clean_pattern(bad)

    def test_what_is_kept_is_clean(self):
        nan = float("nan")
        self.assertEqual(finish.clean_frame({"angle": nan, "shape": "7:3", "x": 1, "caption": 5, "date": "2026-02-30"}), {})
        self.assertEqual(finish.clean_frame({"angle": 99, "shape": ["a"], "x": -7}), {"angle": 15.0, "x": -1.0})
        self.assertEqual(finish.clean_frame({"angle": True, "x": 0.5}), {})
        self.assertEqual(finish.clean_roll({"camera": "a\nb\x00c", "date": "1999-13", "other": "x", "film": "f" * 900}), {"camera": "a b c", "film": "f" * 80})
        self.assertEqual([finish.date_of(d) for d in ("1999", "1999-12", "1999-12-31", "99", "", None)], ["1999", "1999-12", "1999-12-31", "", "", ""])

    def test_the_xmp_is_sound_whatever_was_typed(self):
        about = {k: NASTY for k in ("title", "caption", "author", "copyright", "camera", "lens", "film", "place", "keywords")}
        about = {k: finish.line_of_text(v, 100) for k, v in about.items()}
        text = finish.xmp({**about, "date": "1999-12"}).decode()
        root = ET.fromstring(text.split("?>", 1)[1].rsplit("<?xpacket", 1)[0])
        self.assertIn(about["caption"], [e.text for e in root.iter()])
        self.assertIsNone(finish.xmp({}))


class Kept(Served):
    def put(self, body):
        req = urllib.request.Request(f"http://127.0.0.1:{self.http.server_address[1]}/api/finish", method="PUT", data=json.dumps(body).encode())
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_kept_by_the_place_on_the_film(self):
        status, out = self.put({"frames": {"2": {"angle": 1.5}, "3": {"shape": "1:1"}}, "roll": {"film": "Ektar"}})
        self.assertEqual((status, out["frames"], out["roll"]), (200, {"2": {"angle": 1.5}, "3": {"shape": "1:1"}}, {"film": "Ektar"}))
        self.assertEqual(out["sizes"]["3"][0], out["sizes"]["3"][1])
        self.assertEqual(finish.read(self.folder, self.scan.windows[1:])["frames"], {1: {"angle": 1.5}, 2: {"shape": "1:1"}})  # frame 1 cut away
        self.put({"frames": {"2": {}}})
        self.assertEqual(json.loads(self.call("/api/finish")[1])["frames"], {"3": {"shape": "1:1"}})
        for bad in ({"frames": {"99": {}}}, {"frames": {"x": {}}}, {"frames": []}, {"frames": {"1": 3}}, {"roll": 1}):
            self.assertEqual(self.put(bad)[0], 400, bad)

    def test_a_file_someone_else_wrote_ends_nothing(self):
        for text in ("[]", "{", '{"frames": [1, {"line": "x"}, {"line": 1e999}, {"line": true}], "roll": []}', '{"frames": {"1": {}}}'):
            (self.folder / "finish.json").write_text(text)
            self.assertEqual(self.scan.finish(), {"roll": {}, "frames": {}})

    def test_every_format_is_straightened_named_and_described(self):
        roll = {"name": "Kip burn", "film": "Ektar 100", "camera": "Nikon F3", "author": "Se\u00e1n", "copyright": "\u00a9 Se\u00e1n", "date": "2026-10-04", "keywords": "burn, autumn"}
        plain = {f: self.scan.export([1], f)[0] for f in ("tiff", "jpeg", "dng")}
        self.put({"roll": roll, "frames": {"1": {"angle": 2.0, "shape": "1:1", "caption": "The bridge <1>"}}})
        side = self.scan.finished_size(1, 0)
        targets = [{"format": f} for f in ("tiff", "tiff-prophoto", "jpeg", "instagram", "dng")]
        status, body, _ = self.call("/api/export", {"frames": [1], "names": "{name}_{film}_{frame}", "targets": targets})
        self.assertEqual(status, 200, body)
        files = {r["format"]: self.folder / r["files"][0] for r in json.loads(body)["results"]}
        for fmt, path in files.items():
            self.assertEqual(path.stem, "Kip burn_Ektar 100_1", fmt)
            if fmt == "dng":  # the scanner's own picture stays whole
                self.assertEqual(path.stat().st_size // 5000, (self.folder / plain["dng"]).stat().st_size // 5000)
                continue
            with Image.open(path) as im:
                if fmt != "instagram":
                    self.assertEqual(im.size, tuple(side), fmt)
                said, packet = im.getexif(), im.info.get("xmp") or im.tag_v2.get(700)
                text = lambda t: said.get(t).encode("latin-1", "replace").decode("utf-8", "replace") if isinstance(said.get(t), str) and not said.get(t).isascii() else said.get(t)  # noqa: E731, B023
                self.assertEqual((said[0x0110], said[0x010E]), ("Nikon F3", "The bridge <1>"), fmt)
                self.assertIn(text(0x013B), ("Se\u00e1n", "Se\ufffdn"))
                self.assertIn("Ektar 100", bytes(packet).decode())
                self.assertIn("OpticFilm", said[0x0131])
                if fmt == "jpeg":
                    self.assertEqual(said.get_ifd(0x8769)[0x9003], "2026:10:04 12:00:00")
        again = json.loads(self.call("/api/export", {"frames": [1], "names": "{name}_{film}_{frame}", "targets": [{"format": "jpeg"}]})[1])
        self.assertTrue(again["results"][0]["files"][0].endswith("Kip burn_Ektar 100_1-v2.jpg"))

    def test_one_tiff_is_the_same_file_whichever_way_it_is_written(self):
        """Details alone do not change a pixel: the frame then goes the longer way through export_many."""
        before = np.asarray(Image.open(self.folder / self.scan.export([1], "jpeg")[0]))
        self.put({"roll": {"film": "x"}})
        after = np.asarray(Image.open(self.folder / self.scan.export([1], "jpeg")[0]))
        self.assertTrue(np.array_equal(before, after))

    def test_a_size_is_of_the_finished_picture(self):
        self.put({"frames": {"1": {"shape": "1:1"}}})
        got = self.scan.resized(1, exports.export_options({"format": "jpeg", "resize": "pixels", "resize_to": 500}))
        self.assertEqual(got["size"], [500, 500])

    def test_bad_names_are_a_400(self):
        for bad in (5, ["{frame}"], "x" * 200):
            self.assertEqual(self.call("/api/export", {"frames": [1], "names": bad, "targets": [{"format": "jpeg"}]})[0], 400)

    def test_the_preview_shows_it_and_the_dng_does_not(self):
        whole = Image.open(io.BytesIO(self.call("/api/export/preview?frame=1&format=jpeg")[1])).size
        self.put({"frames": {"1": {"shape": "1:1"}}})
        cut = Image.open(io.BytesIO(self.call("/api/export/preview?frame=1&format=jpeg")[1])).size
        self.assertNotEqual(whole, cut)
        self.assertLessEqual(abs(cut[0] - cut[1]), 1)
        self.assertEqual(Image.open(io.BytesIO(self.call("/api/export/preview?frame=1&format=dng")[1])).size, whole)

    def test_the_contact_sheet(self):
        self.put({"roll": {"name": "Kip/burn " * 30, "film": NASTY}, "frames": {"1": {"caption": "long " * 60}}})
        for paper, black in (("a4", False), ("a3", True)):
            status, body, _ = self.call("/api/contact-sheet", {"frames": [1, 2, 3], "paper": paper, "black": black})
            self.assertEqual(status, 200, body)
            path = self.folder / json.loads(body)["file"]
            self.assertEqual(path.parent, self.folder / "export")
            with Image.open(path) as im:
                self.assertEqual((im.size, im.info["dpi"]), (finish.SHEET[paper], (300, 300)))
        for bad in ({}, {"frames": [99]}, {"frames": [True]}, {"frames": [1], "paper": "a0"}, {"frames": [1], "folder": "relative"}, {"frames": "1"}):
            self.assertEqual(self.call("/api/contact-sheet", bad)[0], 400, bad)

    def test_a_grid_holds_every_picture(self):
        for n in range(1, 41):
            cols, rows = finish.grid(n, (2200, 3000), 1.5)
            self.assertGreaterEqual(cols * rows, n)
        self.assertEqual(Path(self.folder).name, "film")


if __name__ == "__main__":
    unittest.main()

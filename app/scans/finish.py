"""What is done to a frame after it is developed, and said about it: straightened, cropped to a shape, its file named, the
details of the photograph written into it, and the contact sheet of the strip. Kept in finish.json beside the pass.

Not part of the development: Edit and Dust show the whole frame as it lies on the film, and their corrections and marks stay
where they are. The export and its preview turn and cut the finished picture last (Exports.export_many, Exports.preview). A
DNG is the scanner's own picture and is neither turned nor cut.

finish.json: {"roll": {"name", "camera", "lens", "film", "date", "author", "copyright", "place", "keywords"},
              "frames": [{"line": middle line of the frame in the pass, "angle", "shape", "x", "y", "caption", "date"}]}
A frame is found again by its place on the film, so a new cut of the strip does not hand its angle to the frame beside it.
"""

from __future__ import annotations

import html
import json
import math
import re
import threading
import unicodedata
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from app.system import jsonfile
from optiscan.core import atomic

FILE = "finish.json"
ANGLE = 15.0  # degrees either way
SHAPES = {"": None, "3:2": 3 / 2, "4:3": 4 / 3, "5:4": 5 / 4, "7:5": 7 / 5, "a": math.sqrt(2), "16:9": 16 / 9, "1:1": 1.0}  # long side to short; "a": A5 to A2 paper
ROLL = {"name": 80, "camera": 80, "lens": 80, "film": 80, "date": 10, "author": 120, "copyright": 200, "place": 120, "keywords": 300}  # and the most characters of each
CAPTION = 500
PATTERN = 120  # characters of a pattern of file names
TOKENS = ("name", "scan", "frame", "film", "camera", "date")
NAME_BYTES = 180  # of a file name without its ending: the disks take 255, and "-v2" is still to come
_DATE = re.compile(r"\d{4}(-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?)?")
_lock = threading.Lock()


def line_of_text(value, most: int) -> str:
    """One line of what the person typed: no control characters, no more than `most`."""
    if not isinstance(value, str):
        return ""
    return " ".join("".join(" " if unicodedata.category(c) in ("Cc", "Zl", "Zp") else c for c in value if unicodedata.category(c) != "Cs").split())[:most].strip()


def date_of(value) -> str:
    """A year, a month or a day (2026, 2026-12, 2026-12-29); "" for anything else, a day that does not exist too."""
    value = line_of_text(value, 10)
    if not _DATE.fullmatch(value):
        return ""
    if len(value) == 10:
        import datetime
        try:
            datetime.date.fromisoformat(value)
        except ValueError:
            return ""
    return value


def number(value, most: float, digits: int) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return 0.0
    return round(min(most, max(-most, float(value))), digits)


def clean_roll(given) -> dict:
    given = given if isinstance(given, dict) else {}
    out = {k: date_of(given.get(k)) if k == "date" else line_of_text(given.get(k), most) for k, most in ROLL.items()}
    return {k: v for k, v in out.items() if v}


def clean_frame(given) -> dict:
    """The finish of one frame, only what differs from none: {} for a frame that is written as it is."""
    given = given if isinstance(given, dict) else {}
    shape = given.get("shape")
    out = {"angle": number(given.get("angle"), ANGLE, 1), "shape": shape if isinstance(shape, str) and shape in SHAPES else "",
           "x": number(given.get("x"), 1, 3), "y": number(given.get("y"), 1, 3),
           "caption": line_of_text(given.get("caption"), CAPTION), "date": date_of(given.get("date"))}
    if not out["angle"] and not out["shape"]:
        out["x"] = out["y"] = 0.0  # nothing is cut away, so there is nothing to move
    return {k: v for k, v in out.items() if v}


# ---- the file ----

def _middle(window) -> int:
    return (int(window[0]) + int(window[1])) // 2


def read(folder: Path, windows) -> dict:
    """{"roll": {...}, "frames": {number of the frame: its finish}} for the frames as they are cut now."""
    kept = jsonfile.read(folder / FILE)
    listed = kept.get("frames") if isinstance(kept.get("frames"), list) else []
    frames = {}
    for f in listed:
        line = f.get("line") if isinstance(f, dict) else None
        if isinstance(line, bool) or not isinstance(line, (int, float)) or not math.isfinite(line):
            continue
        inside = [n for n, w in enumerate(windows, 1) if w[0] <= line < w[1]]
        if inside and (own := clean_frame(f)):
            frames[min(inside, key=lambda n: abs(_middle(windows[n - 1]) - line))] = own
    return {"roll": clean_roll(kept.get("roll")), "frames": frames}


def write(folder: Path, windows, roll=None, frames: dict | None = None) -> dict:
    """Keeps `roll` and the finish of the frames in `frames` ({number: finish}); what is not given stays. Returns read()."""
    with _lock:
        now = read(folder, windows)
        if roll is not None:
            now["roll"] = clean_roll(roll)
        for n, f in (frames or {}).items():
            if not 1 <= n <= len(windows):
                raise ValueError("no such frame")
            now["frames"][n] = clean_frame(f)
        listed = [{"line": _middle(windows[n - 1]), **f} for n, f in sorted(now["frames"].items()) if f]
        if listed or now["roll"] or (folder / FILE).exists():
            atomic.write(folder / FILE, json.dumps({"roll": now["roll"], "frames": listed}, indent=1, ensure_ascii=False))
        return read(folder, windows)


# ---- the picture ----

def alters(f: dict) -> bool:
    return bool(f.get("angle") or f.get("shape"))


def cut_of(width: int, height: int, f: dict) -> tuple:
    """(width, height of the piece, its centre x, y in the frame, the angle in radians) for a frame of `width` x `height`:
    the largest upright piece of the shape that lies wholly in the turned frame, moved by x and y (-1 to 1) as far as there is room."""
    a = math.radians(f.get("angle", 0.0))
    c, s = math.cos(a), abs(math.sin(a))
    ratio = SHAPES.get(f.get("shape", ""), None)
    ratio = width / height if ratio is None else ratio if width >= height else 1 / ratio
    h = min(width / (ratio * c + s), height / (ratio * s + c))
    w = min(width, max(1, int(ratio * h + 1e-6)))
    h = min(height, max(1, int(h + 1e-6)))
    reach_x, reach_y = (w * c + h * s) / 2, (w * s + h * c) / 2
    return w, h, width / 2 + f.get("x", 0.0) * max(0.0, width / 2 - reach_x), height / 2 + f.get("y", 0.0) * max(0.0, height / 2 - reach_y), a


def size_of(width: int, height: int, f: dict) -> tuple:
    return cut_of(width, height, f)[:2] if alters(f) else (width, height)


def finished(picture: np.ndarray, f: dict) -> np.ndarray:
    """`picture` (H, W, 3; 8 or 16 bit) straightened (clockwise for an angle above 0) and cut to its shape. Without an angle the
    pixels are the frame's own; with one each colour is drawn anew once, cubic, in float."""
    if not alters(f):
        return picture
    height, width = picture.shape[:2]
    w, h, x, y, a = cut_of(width, height, f)
    if not a:
        left, top = min(width - w, max(0, round(x - w / 2))), min(height - h, max(0, round(y - h / 2)))
        return np.ascontiguousarray(picture[top : top + h, left : left + w])
    c, s = math.cos(a), math.sin(a)
    data = (c, s, x - c * w / 2 - s * h / 2, -s, c, y + s * w / 2 - c * h / 2)
    out = np.empty((h, w, 3), picture.dtype)
    top = np.iinfo(picture.dtype).max
    padded = np.pad(picture, ((2, 2), (2, 2), (0, 0)), mode="edge")  # else the cubic has nothing beside the last pixels, and leaves them black
    data = (data[0], data[1], data[2] + 2, data[3], data[4], data[5] + 2)
    for k in range(3):
        one = Image.fromarray(padded[..., k].astype(np.float32), "F").transform((w, h), Image.Transform.AFFINE, data, Image.Resampling.BICUBIC)
        out[..., k] = np.clip(np.rint(np.asarray(one)), 0, top)
    return out


# ---- the names of the files ----

def clean_pattern(given) -> str:
    """The pattern of the file names, "" for the names the program gives by itself. A word in brackets that is none of
    TOKENS is the person's own, typed as the others are written: it stays, without its brackets. ValueError: no text, or too long."""
    if given in (None, ""):
        return ""
    if not isinstance(given, str) or len(given) > PATTERN:
        raise ValueError(f"names: a text of at most {PATTERN} characters")
    parts = re.split(r"(?i)\{\s*(%s)\s*\}" % "|".join(TOKENS), given)  # every second one a word of TOKENS
    out = "".join("{%s}" % p.lower() if i % 2 else re.sub(r"[{}]", "", p) for i, p in enumerate(parts))
    return line_of_text(out, PATTERN)


def plain(text: str) -> str:
    """`text` as a part of a file name on any disk: no folder, no character a Mac or Windows refuses."""
    return re.sub(r"\s+", " ", re.sub(r'[/\\:*?"<>|\x00-\x1f\x7f]+', "-", re.sub("[\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]", "", unicodedata.normalize("NFC", text)))).strip()


def file_name(pattern: str, words: dict) -> str:
    """The name of one file, without its ending. A pattern without {frame} gets the number at its end: every frame has its own
    file. A word that is not known is left out, with the sign that joined it."""
    if "{frame}" not in pattern:
        pattern += "-{frame}"
    out = pattern
    for t in TOKENS:
        if not words.get(t):
            out = re.sub(r"[ _.\-]*\{%s\}" % t, "", out)
    out = plain(re.sub(r"\{(\w+)\}", lambda m: str(words.get(m[1], "")), out)).strip(" ._-")
    while len(out.encode()) > NAME_BYTES:  # the number of the frame stays: it is cut out of the beginning
        out = out[1:]
    out = out.strip(" ._-") or f"frame-{words.get('frame', 0)}"
    return "_" + out if re.fullmatch(r"(?i)(con|prn|aux|nul|com\d|lpt\d)", out.split(".")[0]) else out


# ---- the details in the file ----

def details(roll: dict, f: dict) -> dict:
    """What is said of one photograph: the strip's details, with the caption and the date of its own."""
    out = {k: v for k, v in roll.items() if k != "name"}
    return {**out, **({"title": roll["name"]} if roll.get("name") else {}), **{k: f[k] for k in ("caption", "date") if f.get(k)}}


def exif_date(date: str) -> str:
    """The date as the EXIF has it. It knows only whole days: a month or a year alone is its first day."""
    parts = (date.split("-") + ["01", "01"])[:3]
    return ":".join(parts) + " 12:00:00"


def words_for(about: dict, made: dict) -> dict:
    """The words of a TIFF or JPEG by their tag: `made` (tiff.made_by) with the details. The camera that took the photograph takes the place of the
    scanner in Model, where the programs look for it; the scanner is then named with the software."""
    out = dict(made)
    if about.get("camera"):
        if scanner := out.pop(0x0110, None):
            out[0x0131] = f"{out[0x0131]} ({out.get(0x010F, '')} {scanner})"
        out.pop(0x010F, None)
        out[0x0110] = about["camera"]
    if text := about.get("caption") or about.get("title"):
        out[0x010E] = text
    if about.get("author"):
        out[0x013B] = about["author"]
    if about.get("copyright"):
        out[0x8298] = about["copyright"]
    return out


def xmp(about: dict) -> bytes | None:
    """The details as XMP, which every photo program reads in a JPEG and in a TIFF, any language in it; None when there are none."""
    if not about:
        return None
    say = lambda v: html.escape(v, quote=True)  # noqa: E731
    alt = lambda tag, v: f"<{tag}><rdf:Alt><rdf:li xml:lang=\"x-default\">{say(v)}</rdf:li></rdf:Alt></{tag}>"  # noqa: E731
    parts = []
    if about.get("title"):
        parts.append(alt("dc:title", about["title"]))
    if about.get("caption"):
        parts.append(alt("dc:description", about["caption"]))
    if about.get("author"):
        parts.append(f"<dc:creator><rdf:Seq><rdf:li>{say(about['author'])}</rdf:li></rdf:Seq></dc:creator>")
    if about.get("copyright"):
        parts.append(alt("dc:rights", about["copyright"]))
    subjects = [w.strip() for w in about.get("keywords", "").split(",") if w.strip()] + ([about["film"]] if about.get("film") else [])
    if subjects:
        parts.append("<dc:subject><rdf:Bag>" + "".join(f"<rdf:li>{say(w)}</rdf:li>" for w in dict.fromkeys(subjects)) + "</rdf:Bag></dc:subject>")
    if about.get("camera"):
        parts.append(f"<tiff:Model>{say(about['camera'])}</tiff:Model>")
    if about.get("lens"):
        parts.append(f"<exifEX:LensModel>{say(about['lens'])}</exifEX:LensModel><aux:Lens>{say(about['lens'])}</aux:Lens>")
    if about.get("date"):
        parts.append(f"<photoshop:DateCreated>{about['date']}</photoshop:DateCreated><exif:DateTimeOriginal>{about['date']}</exif:DateTimeOriginal>")
    if about.get("place"):
        parts.append(f"<Iptc4xmpCore:Location>{say(about['place'])}</Iptc4xmpCore:Location>")
    return ('<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
            '<rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:tiff="http://ns.adobe.com/tiff/1.0/" xmlns:exif="http://ns.adobe.com/exif/1.0/" '
            'xmlns:exifEX="http://cipa.jp/exif/1.0/" xmlns:aux="http://ns.adobe.com/exif/1.0/aux/" xmlns:photoshop="http://ns.adobe.com/photoshop/1.0/" '
            'xmlns:Iptc4xmpCore="http://iptc.org/std/Iptc4xmpCore/1.0/xmlns/">' + "".join(parts) + '</rdf:Description></rdf:RDF></x:xmpmeta><?xpacket end="w"?>').encode()


# ---- the contact sheet ----

SHEET = {"a4": (2480, 3508), "a3": (3508, 4961)}  # pixels at 300 dpi, upright


def _font(size: int, text: str = ""):
    """A font of the computer for `text`: a Mac's Helvetica, or the one with the letters of nearly every language."""
    latin = all(ord(c) < 0x250 or 0x2010 <= ord(c) < 0x2040 for c in text)
    names = ["/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf", "DejaVuSans.ttf"]
    for name in names if latin else names[1:]:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def _fitted(draw, text: str, font, width: int) -> str:
    """`text`, cut with an ellipsis where it is longer than `width`."""
    if draw.textlength(text, font=font) <= width:
        return text
    while text and draw.textlength(text + "\u2026", font=font) > width:
        text = text[:-1]
    return text.rstrip() + "\u2026"


def grid(count: int, area: tuple, shape: float) -> tuple:
    """(columns, rows) that show `count` pictures of `shape` (width to height) largest in `area` (width, height)."""
    best = (1, count, 0.0)
    for cols in range(1, count + 1):
        rows = -(-count // cols)
        side = min(area[0] / cols, area[1] / rows * shape)
        if side > best[2] * 1.001:
            best = (cols, rows, side)
    return best[:2]


def sheet(pictures: list, title: str, line: str, paper: str = "a4", black: bool = False) -> Image.Image:
    """The contact sheet at 300 dpi: `pictures` is [(picture as a PIL image, its words)]; `title` and `line` stand above them."""
    width, height = SHEET[paper]
    ground, ink, soft = ((18, 18, 18), (240, 240, 240), (165, 165, 165)) if black else ((255, 255, 255), (20, 20, 20), (105, 105, 105))
    page, k = Image.new("RGB", (width, height), ground), width / 2480
    draw, edge = ImageDraw.Draw(page), round(140 * k)
    big, small = _font(round(64 * k), title), _font(round(34 * k), line + "".join(said for _, said in pictures))
    y = edge
    if title:
        draw.text((edge, y), _fitted(draw, title, big, width - 2 * edge), font=big, fill=ink)
        y += round(92 * k)
    if line:
        draw.text((edge, y), _fitted(draw, line, small, width - 2 * edge), font=small, fill=soft)
        y += round(60 * k)
    y += round(30 * k) if title or line else 0
    gap, words = round(50 * k), round(60 * k)
    area = (width - 2 * edge + gap, height - y - edge + gap)
    wide = sorted(p.width / p.height for p, _ in pictures)[len(pictures) // 2]
    cols, rows = grid(len(pictures), area, max(0.6, wide) * 0.96)
    cell = (area[0] // cols - gap, min(area[1] // rows, round((area[0] // cols - gap) * (1 if wide <= 1.05 else 0.7) + words + gap)) - gap - words)
    for i, (p, said) in enumerate(pictures):
        left, top = edge + (i % cols) * (cell[0] + gap), y + (i // cols) * (cell[1] + gap + words)
        f = min(cell[0] / p.width, cell[1] / p.height)
        one = p.resize((max(1, round(p.width * f)), max(1, round(p.height * f))), Image.Resampling.LANCZOS)
        page.paste(one, (left + (cell[0] - one.width) // 2, top + (cell[1] - one.height) // 2))
        draw.text((left + cell[0] / 2, top + cell[1] + round(12 * k)), _fitted(draw, said, small, cell[0]), font=small, fill=soft, anchor="ma")
    return page

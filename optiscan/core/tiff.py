"""Uncompressed 16-bit TIFF, RGB or grey, written row by row. Standard library only."""

from __future__ import annotations

import struct

from . import atomic

_ASCII, _SHORT, _LONG, _RATIONAL, _UNDEFINED = 2, 3, 4, 5, 7
DESCRIPTION, ICC_PROFILE = 0x010E, 34675
XMP = 700


def header(width: int, height: int, dpi: int, dpi_down: int | None = None, icc: bytes | None = None,
           made: dict | None = None, xmp: bytes | None = None, samples: int = 3) -> bytes:
    """Everything before the pixel data: little-endian, one strip. `dpi_down`
    is the resolution down the picture where it differs from the one across.
    `icc` is an ICC profile to embed (tag 34675), `made` words by their tag (made_by), `xmp` a packet of XMP (tag 700); without them the header is as
    it always was. `samples` of a pixel: 3, or 1 for a grey picture."""
    if width * height * 2 * samples > MOST - (1 << 20):
        raise ValueError(f"a TIFF holds 4 GB at the most, and {width} x {height} pixels are {width * height * 2 * samples / 1e9:.1f} GB: "
                         "export the frames one by one, or at 3600 dpi")
    tags = [  # (tag, type, count, value or None for "stored after the directory")
        (256, _LONG, 1, width),
        (257, _LONG, 1, height),
        (258, _SHORT, samples, 16 if samples == 1 else None),  # bits per sample
        (259, _SHORT, 1, 1),         # no compression
        (262, _SHORT, 1, 2 if samples == 3 else 1),  # RGB, or grey with 0 for black
        (273, _LONG, 1, None),       # strip offset
        (277, _SHORT, 1, samples),   # samples per pixel
        (278, _LONG, 1, height),     # rows per strip
        (279, _LONG, 1, width * height * 2 * samples),
        (282, _RATIONAL, 1, None),   # x resolution
        (283, _RATIONAL, 1, None),   # y resolution
        (284, _SHORT, 1, 1),         # samples of a pixel stored together
        (296, _SHORT, 1, 2),         # resolution in inches
    ]
    if icc:
        tags.append((ICC_PROFILE, _UNDEFINED, len(icc), None))
    if xmp:
        tags.append((XMP, _UNDEFINED, len(xmp), None))
    extra = struct.pack("<3H", 16, 16, 16) + b"\x00\x00" + struct.pack("<4L", dpi, 1, dpi_down or dpi, 1)
    icc_at = len(extra)
    if icc:
        extra += icc + b"\x00" * (len(icc) % 2)  # the pixel data starts on an even byte
    xmp_at = len(extra)
    if xmp:
        extra += xmp + b"\x00" * (len(xmp) % 2)
    words = {tag: text.encode("utf-8", "replace") + b"\x00" for tag, text in (made or {}).items()}
    words = {tag: word.ljust(5, b"\x00") for tag, word in words.items()}  # one of four bytes or less would lie in the entry itself
    tags = sorted([*tags, *((tag, _ASCII, len(word), None) for tag, word in words.items())])
    extra_at, words_at = 8 + 2 + 12 * len(tags) + 4, {}
    for tag, word in words.items():
        words_at[tag] = extra_at + len(extra)
        extra += word + b"\x00" * (len(word) % 2)
    stored = {**words_at, 258: extra_at, 282: extra_at + 8, 283: extra_at + 16, 273: extra_at + len(extra), ICC_PROFILE: extra_at + icc_at, XMP: extra_at + xmp_at}
    out = struct.pack("<2sHL", b"II", 42, 8) + struct.pack("<H", len(tags))
    for tag, kind, count, value in tags:
        value = stored[tag] if value is None else value
        packed = struct.pack("<H", value) + b"\x00\x00" if kind == _SHORT and count == 1 else struct.pack("<L", value)
        out += struct.pack("<HHL", tag, kind, count) + packed
    return out + struct.pack("<L", 0) + extra


def made_by(scanner: str | None) -> dict:
    """The words of the picture's maker, as in the JPEGs (picture/develop.py save_jpeg): Software, and Make and Model of the scanner."""
    return {0x0131: "OptiScan 135i", **({0x010F: "Plustek", 0x0110: scanner} if scanner else {})}


MOST = 0xFFFFFFFF  # bytes: the offsets of a TIFF have 32 bits


def write(path, width: int, height: int, rows, dpi: int, dpi_down: int | None = None, icc: bytes | None = None,
          made: dict | None = None, xmp: bytes | None = None, samples: int = 3) -> None:
    """`rows`: `height` byte strings of `width` pixels, each three
    little-endian 16-bit samples (red, green, blue), or `samples` 1: one, grey. `icc`: a profile to embed. `made`: made_by. `xmp`: a packet to embed. The file is there whole or not at all."""
    with atomic.writing(path) as f:
        f.write(header(width, height, dpi, dpi_down, icc, made, xmp, samples))
        n = 0
        for row in rows:
            if len(row) != width * 2 * samples:
                raise ValueError(f"row {n} has {len(row)} bytes, not {width * 2 * samples}")
            f.write(row)
            n += 1
        if n != height:
            raise ValueError(f"{n} rows written, not {height}")

#!/usr/bin/env python3
"""Write the competition image to the grader's output directory.

The final artwork is rendered during development and shipped with the entry so
that the offline grader run is exact, deterministic, and independent of any
third-party imaging library.  A small standard-library PNG renderer is kept as
a fallback so the entrypoint still emits a valid image if the asset is absent.
"""

from __future__ import annotations

import os
import shutil
import struct
import zlib
from pathlib import Path

WIDTH = 1024
HEIGHT = 1024


def png_chunk(kind: bytes, payload: bytes) -> bytes:
    return (
        struct.pack(">I", len(payload))
        + kind
        + payload
        + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
    )


def fallback_png() -> bytes:
    """Return a simple valid warm-toned RGB PNG using only the stdlib."""
    rows = bytearray()
    for y in range(HEIGHT):
        rows.append(0)
        for x in range(WIDTH):
            glow = max(0, 1 - ((x - 360) ** 2 + (y - 300) ** 2) / 520000)
            r = int(105 + 105 * glow + 24 * y / HEIGHT)
            g = int(63 + 73 * glow + 18 * y / HEIGHT)
            b = int(45 + 48 * glow + 12 * y / HEIGHT)
            rows.extend((min(255, r), min(255, g), min(255, b)))
    header = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", header)
        + png_chunk(b"IDAT", zlib.compress(bytes(rows), 9))
        + png_chunk(b"IEND", b"")
    )


def main() -> int:
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.png"
    artwork = Path(__file__).resolve().parent / "artwork.jpg"
    if artwork.is_file():
        shutil.copyfile(artwork, target)
    else:
        target.write_bytes(fallback_png())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

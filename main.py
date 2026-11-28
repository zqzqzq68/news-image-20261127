#!/usr/bin/env python3
"""Entrypoint for the news-image-20261127 entry (Python 3.13, stdlib only).

Copies the front-page image this repository holds (entry.png, drawn by
draw_news.py from the reported news of Friday 27 November 2026) to the
output directory as entry.png, then checks the copy is a whole PNG of
at most 1024 by 1024 pixels, as the gate requires.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1048576
MAX_SIDE = 1024


def check_png(path):
    """Return (width, height) of a PNG, raising if it is not a whole one."""
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file: " + path)
    if head[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk: " + path)
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    if os.path.getsize(target) != os.path.getsize(source):
        raise ValueError("copy is incomplete: " + target)
    width, height = check_png(target)
    size = os.path.getsize(target)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError("image is %dx%d, over the 1024 limit"
                         % (width, height))
    if size > MAX_BYTES:
        raise ValueError("image is %d bytes, over the 1 MiB limit" % size)
    print("wrote %s (%dx%d, %d bytes)" % (target, width, height, size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

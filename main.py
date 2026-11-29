#!/usr/bin/env python3
"""news-image-20261129 entry: copy the front-page image to /output/entry.png.

The image is drawn once and stored in this repository as entry.png; the
program only copies it, so two runs write byte-identical output. The front
page sums up Sunday 29 November 2026: Spain's snap election leads, with
Los Angeles shaken, Taiwan deciding, and the Davis Cup final. Standard
library only; no network.
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")


def picture_problems(path):
    """Gate limits the copied picture is past, one line each; none when fine.

    Reads the PNG header directly: the 8-byte signature, then the IHDR chunk
    whose width sits at bytes 16-19 and height at bytes 20-23.
    """
    problems = []
    size = os.path.getsize(path)
    if size > 1048576:
        problems.append(f"picture cap: entry.png is {size} bytes (max 1048576)")
    with open(path, "rb") as fh:
        head = fh.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        problems.append("picture: entry.png is not a PNG")
    else:
        width, height = struct.unpack(">II", head[16:24])
        if width > 1024 or height > 1024:
            problems.append(
                f"picture cap: entry.png is {width}x{height} pixels (max 1024x1024)"
            )
    return problems


def main():
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    shutil.copyfile(SRC, DST)
    for line in picture_problems(DST):
        print(line, file=sys.stderr)


if __name__ == "__main__":
    main()

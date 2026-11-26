#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261126 submission.

Standard library only, no network. The front page itself is rendered at
build time by draw.py (Pillow); this program only places the finished
``entry.png`` into the output directory and proves the copy is intact.

Behaviour:
  * source image is resolved next to this file, never from the cwd, so
    the grader can run it from any working directory;
  * the PNG header is checked (signature, IHDR, exactly 1024x1024);
  * the copy is hashed and compared with the source, byte for byte;
  * the destination defaults to /output, or $MAKEFUN_OUTPUT_DIR when set,
    or --out <dir> on the command line.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py
Exit code 0 means the entry is in place and verified.
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)
IMAGE_NAME = "entry.png"
DEFAULT_OUT = "/output"


class PngSpec:
    """The shape a valid entry image must have."""

    def __init__(self, width, height):
        self.width = width
        self.height = height

    def check(self, path):
        with open(path, "rb") as handle:
            head = handle.read(33)
        if len(head) < 33 or head[:8] != PNG_MAGIC:
            raise ValueError("%s: not a PNG file" % path)
        if head[12:16] != b"IHDR":
            raise ValueError("%s: PNG without an IHDR chunk" % path)
        width, height = struct.unpack(">II", head[16:24])
        if (width, height) != (self.width, self.height):
            raise ValueError(
                "%s: %dx%d, expected %dx%d"
                % (path, width, height, self.width, self.height)
            )
        return width, height


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def resolve_out_dir(argv):
    """--out wins, then $MAKEFUN_OUTPUT_DIR, then /output."""
    if "--out" in argv:
        at = argv.index("--out")
        if at + 1 >= len(argv):
            raise ValueError("--out needs a directory argument")
        return Path(argv[at + 1])
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    return Path(env) if env else Path(DEFAULT_OUT)


def place_entry(source, out_dir):
    """Copy the entry image and verify the copy matches the source."""
    spec = PngSpec(*EXPECTED_SIZE)
    spec.check(source)
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / IMAGE_NAME
    if dest.resolve() == source.resolve():
        raise ValueError("%s: output is the source itself" % dest)
    shutil.copyfile(source, dest)
    spec.check(dest)
    if dest.stat().st_size != source.stat().st_size:
        raise ValueError("%s: copy size differs from source" % dest)
    if sha256_of(dest) != sha256_of(source):
        raise ValueError("%s: copy differs from source" % dest)
    return dest


def run(argv):
    here = Path(__file__).resolve().parent
    source = here / IMAGE_NAME
    if not source.is_file():
        print("error: %s missing \u2014 run draw.py first" % source,
              file=sys.stderr)
        return 1
    try:
        dest = place_entry(source, resolve_out_dir(argv))
    except (ValueError, OSError) as problem:
        print("error: %s" % problem, file=sys.stderr)
        return 1
    print("wrote %s: %d bytes, sha256 %s"
          % (dest, dest.stat().st_size, sha256_of(dest)))
    print("source sha256 %s" % sha256_of(source))
    return 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))

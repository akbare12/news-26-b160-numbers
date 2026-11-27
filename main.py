#!/usr/bin/env python3
"""news-image-20261126 entry (b160, layout V156): copy entry.png to output.

Standard library only (os, shutil, hashlib, sys) so the grader's
stdlib-only sandbox runs it with no third-party packages installed.
The image itself is rendered at build time by gen.py (Pillow) and
committed to this repository as entry.png; this program only copies
those exact bytes to the output directory, so both grader runs write
identical bytes.
"""
import hashlib
import os
import shutil
import sys

MAX_BYTES = 1048576


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    if not os.path.isfile(src):
        print("missing entry.png next to main.py", file=sys.stderr)
        return 1
    size = os.path.getsize(src)
    if size > MAX_BYTES:
        print("entry.png is %d bytes, over the 1 MiB limit" % size, file=sys.stderr)
        return 1
    with open(src, "rb") as fh:
        blob = fh.read()
    digest = hashlib.sha256(blob).hexdigest()
    if blob[:8] != b"\x89PNG\r\n\x1a\n":
        print("entry.png is not a PNG file", file=sys.stderr)
        return 1
    shutil.copyfile(src, dst)
    if os.path.getsize(dst) != size:
        print("copied file size mismatch", file=sys.stderr)
        return 1
    with open(dst, "rb") as fh:
        if hashlib.sha256(fh.read()).hexdigest() != digest:
            print("copied file hash mismatch", file=sys.stderr)
            return 1
    print("wrote %s (%d bytes, sha256 %s)" % (dst, size, digest))
    print("entry: 50 stories, Thursday 26 November 2026, layout V156")
    return 0


if __name__ == "__main__":
    sys.exit(main())

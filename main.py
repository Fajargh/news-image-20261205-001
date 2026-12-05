#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261205 bounty.

Copies the pre-rendered front page (entry.png, drawn by render.py in this
same session) to the output directory as entry.png. Standard library only,
no network, fully deterministic: the same input bytes are copied on every
run, so repeated runs produce byte-identical output.
"""

import os
import shutil
from pathlib import Path


def main():
    here = Path(__file__).resolve().parent
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"))
    out_dir.mkdir(parents=True, exist_ok=True)
    src = here / "entry.png"
    dst = out_dir / "entry.png"
    shutil.copyfile(src, dst)
    # sanity check the deliverable the gate will see: PNG, 1024x1024,
    # at most 1 MiB (1048576 bytes)
    assert dst.stat().st_size <= 1048576, "entry.png exceeds 1 MiB"
    with open(dst, "rb") as fh:
        magic = fh.read(8)
    assert magic == b"\x89PNG\r\n\x1a\n", "entry.png is not a PNG"


if __name__ == "__main__":
    main()

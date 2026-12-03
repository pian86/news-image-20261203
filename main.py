#!/usr/bin/env python3
"""Write the 3 December 2026 news image to /output/entry.png.

The image itself is the entry: it was drawn beforehand (see
BUILD_LOG.md) and is stored in this repository as entry.png. This
program only copies it to the output path, using the Python standard
library alone -- the grader's image installs nothing, so no third
party package may be imported here.

The copy is byte for byte, so running the program twice writes the
same bytes. No network is used.
"""

import os
from pathlib import Path


def main() -> None:
    source = Path(__file__).resolve().parent / "entry.png"
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target = output_dir / "entry.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(source.read_bytes())
    print(f"Wrote {target} ({target.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

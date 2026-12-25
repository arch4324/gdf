#!/usr/bin/env python3
"""Apply the authored Stage 15–16 implementation patch to the exact Stage 14 source tree."""
from __future__ import annotations

import base64
import hashlib
import lzma
import subprocess
import sys
import tempfile
from pathlib import Path

PATCH_PARTS = (
    ".github/patches/stage15_16.part1.b64",
    ".github/patches/stage15_16.part2.b64",
    ".github/patches/stage15_16.part3.b64",
    ".github/patches/stage15_16.part4.b64",
    ".github/patches/stage15_16.part5.b64",
)
EXPECTED_PATCH_SHA256 = "2943f7e425b27fb778093ad293273e62659ea526fb0ae56651280b11d6062fb3"

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage15_16.py <project-root>", file=sys.stderr)
        return 2

    repo = Path(__file__).resolve().parents[2]
    root = Path(sys.argv[1]).resolve()
    encoded = "".join((repo / part).read_text(encoding="ascii").strip() for part in PATCH_PARTS)
    patch = lzma.decompress(base64.b64decode(encoded, validate=True))
    digest = hashlib.sha256(patch).hexdigest()
    if digest != EXPECTED_PATCH_SHA256:
        raise RuntimeError(f"Stage 15–16 patch checksum mismatch: {digest}")

    with tempfile.NamedTemporaryFile(suffix=".patch") as patch_file:
        patch_file.write(patch)
        patch_file.flush()
        subprocess.run(
            ["git", "apply", "--whitespace=nowarn", patch_file.name],
            cwd=root,
            check=True,
        )

    print(f"Stage 15–16 source patch applied ({len(patch)} bytes; SHA-256 verified).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

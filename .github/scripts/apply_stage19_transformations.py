#!/usr/bin/env python3
"""Apply Stage 19 transformation source implementation."""
from __future__ import annotations

import base64
import hashlib
import lzma
import subprocess
import sys
import tempfile
from pathlib import Path

PATCH_PARTS = (
    ".github/patches/v5/stage19.part1.b64",
    ".github/patches/v5/stage19.part2.b64",
    ".github/patches/v5/stage19.part3.b64",
    ".github/patches/v5/stage19.part4.b64",
)
EXPECTED_PATCH_SHA256 = "b26db08d7acd126e056f378443941474bdc0acb5c0309c68d1cb758c2e9e5b22"

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage19_transformations.py <project-root>", file=sys.stderr)
        return 2
    repo = Path(__file__).resolve().parents[2]
    root = Path(sys.argv[1]).resolve()
    encoded = "".join((repo / part).read_text(encoding="ascii").strip() for part in PATCH_PARTS)
    patch = lzma.decompress(base64.b64decode(encoded, validate=True))
    digest = hashlib.sha256(patch).hexdigest()
    if digest != EXPECTED_PATCH_SHA256:
        raise RuntimeError(f"Stage 19 patch checksum mismatch: {digest}")
    with tempfile.NamedTemporaryFile(suffix=".patch") as patch_file:
        patch_file.write(patch)
        patch_file.flush()
        subprocess.run(
            ["git", "apply", "--directory=project", "--whitespace=nowarn", patch_file.name],
            cwd=repo,
            check=True,
        )
    required = (
        root / "src/main/java/ru/jujutsucraft/combat/TransformationService.java",
        root / "src/main/java/ru/jujutsucraft/client/SorcererTerminalScreen.java",
        root / "docs/STAGE19_TRANSFORMATIONS_B_MENU_RU.md",
    )
    missing = [str(path.relative_to(root)) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Stage 19 source files missing after patch: " + ", ".join(missing))
    source = required[0].read_text(encoding="utf-8")
    if sum(1 for line in source.splitlines() if line.strip().startswith('f("')) != 9:
        raise RuntimeError("Stage 19 should define exactly nine transformation pairs.")
    print(f"Stage 19 patch applied ({len(patch)} bytes; SHA-256 verified; required files present).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

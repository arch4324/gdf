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
    ".github/patches/v2/stage15_16.part1.b64",
    ".github/patches/v2/stage15_16.part2.b64",
    ".github/patches/v2/stage15_16.part3.b64",
    ".github/patches/v2/stage15_16.part4.b64",
    ".github/patches/v2/stage15_16.part5.b64",
    ".github/patches/v2/stage15_16.part6.b64",
)
EXPECTED_PATCH_SHA256 = "81cfd541ab68dc85b7f69a71018d806fe1d3c8c41c2d297c2c0ba41f883e55b3"

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage15_16.py <project-root>", file=sys.stderr)
        return 2

    repo = Path(__file__).resolve().parents[2]
    root = Path(sys.argv[1]).resolve()
    print(f"Stage 15–16 apply cwd={Path.cwd()} root={root} root_exists={root.is_dir()} build_gradle={(root / 'build.gradle').is_file()}")
    encoded = "".join((repo / part).read_text(encoding="ascii").strip() for part in PATCH_PARTS)
    patch = lzma.decompress(base64.b64decode(encoded, validate=True))
    digest = hashlib.sha256(patch).hexdigest()
    if digest != EXPECTED_PATCH_SHA256:
        raise RuntimeError(f"Stage 15–16 patch checksum mismatch: {digest}")

    with tempfile.NamedTemporaryFile(suffix=".patch") as patch_file:
        patch_file.write(patch)
        patch_file.flush()
        subprocess.run(
            ["git", "apply", "--directory=project", "--whitespace=nowarn", patch_file.name],
            cwd=repo,
            check=True,
        )

    discovered = list(root.rglob("ShikigamiService.java")) if root.is_dir() else []
    print("ShikigamiService candidates after patch:", [str(path) for path in discovered])
    required = (root / "src/main/java/ru/jujutsucraft/entities/ShikigamiService.java", root / "docs/STAGE15_TEN_SHADOWS_MAHORAGA_RITUAL_HUD_RU.md", root / "docs/STAGE16_SHIKIGAMI_COMBAT_ROLES_RU.md")
    missing = [str(path.relative_to(root)) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Stage 15–16 source files missing after patch: " + ", ".join(missing))
    print(f"Stage 15–16 source patch applied ({len(patch)} bytes; SHA-256 verified; required files present).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Apply Stage 18 achievement catalogue and progression integration."""
from __future__ import annotations

import base64
import hashlib
import lzma
import subprocess
import sys
import tempfile
from pathlib import Path

PATCH_PARTS = (
    ".github/patches/v4/stage18.part1.b64",
    ".github/patches/v4/stage18.part2.b64",
    ".github/patches/v4/stage18.part3.b64",
    ".github/patches/v4/stage18.part4.b64",
)
EXPECTED_PATCH_SHA256 = "d6f62391e130f18cf9dd1d977d729aa839174bf017b99f2aeeeeaa4d85dc7369"

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage18_achievements.py <project-root>", file=sys.stderr)
        return 2

    repo = Path(__file__).resolve().parents[2]
    root = Path(sys.argv[1]).resolve()
    encoded = "".join((repo / part).read_text(encoding="ascii").strip() for part in PATCH_PARTS)
    patch = lzma.decompress(base64.b64decode(encoded, validate=True))
    digest = hashlib.sha256(patch).hexdigest()
    if digest != EXPECTED_PATCH_SHA256:
        raise RuntimeError(f"Stage 18 patch checksum mismatch: {digest}")

    with tempfile.NamedTemporaryFile(suffix=".patch") as patch_file:
        patch_file.write(patch)
        patch_file.flush()
        subprocess.run(
            ["git", "apply", "--directory=project", "--whitespace=nowarn", patch_file.name],
            cwd=repo,
            check=True,
        )

    achievement = root / "src/main/java/ru/jujutsucraft/achievements/AchievementService.java"
    docs = root / "docs/STAGE18_ACHIEVEMENTS_200_RU.md"
    action = root / "src/main/java/ru/jujutsucraft/combat/ActionService.java"
    missing = [str(path.relative_to(root)) for path in (achievement, docs, action) if not path.is_file()]
    if missing:
        raise FileNotFoundError("Stage 18 source files missing after patch: " + ", ".join(missing))
    source = achievement.read_text(encoding="utf-8")
    if "out.size() != 200" not in source:
        raise RuntimeError("Stage 18 catalogue does not contain its 200-entry invariant.")
    if "achievement_page" not in action.read_text(encoding="utf-8"):
        raise RuntimeError("Stage 18 achievement paging action is missing.")

    print(f"Stage 18 patch applied ({len(patch)} bytes; SHA-256 verified; required source files present).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

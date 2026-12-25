#!/usr/bin/env python3
"""Apply Stage 24 clan inheritance and passive bonuses source patch."""
from __future__ import annotations

import base64
import hashlib
import lzma
import subprocess
import sys
import tempfile
from pathlib import Path

PATCH_PARTS = (
    ".github/patches/v9/stage24.part1.b64",
    ".github/patches/v9/stage24.part2.b64",
)
EXPECTED_PATCH_SHA256 = "c076c27bdf28fab85a214b7f9d30428bb3e3c8b3dd64daa8d9509a9ba0189e6f"

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage24_clan_inheritance.py <project-root>", file=sys.stderr)
        return 2
    repo = Path(__file__).resolve().parents[2]
    root = Path(sys.argv[1]).resolve()
    encoded = "".join((repo / part).read_text(encoding="ascii").strip() for part in PATCH_PARTS)
    patch = lzma.decompress(base64.b64decode(encoded, validate=True))
    digest = hashlib.sha256(patch).hexdigest()
    if digest != EXPECTED_PATCH_SHA256:
        raise RuntimeError(f"Stage 24 patch checksum mismatch: {digest}")
    with tempfile.NamedTemporaryFile(suffix=".patch") as patch_file:
        patch_file.write(patch)
        patch_file.flush()
        subprocess.run(
            ["git", "apply", "--directory=project", "--whitespace=nowarn", patch_file.name],
            cwd=repo,
            check=True,
        )
    required = (
        root / "docs/STAGE24_CLAN_INHERITANCE_PASSIVES_RU.md",
        root / "src/main/java/ru/jujutsucraft/progression/ClanService.java",
        root / "src/main/java/ru/jujutsucraft/progression/TechniquePool.java",
        root / "src/main/java/ru/jujutsucraft/progression/ProgressionService.java",
        root / "src/main/java/ru/jujutsucraft/entities/ShikigamiService.java",
    )
    missing = [str(path.relative_to(root)) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Stage 24 source files missing: " + ", ".join(missing))
    clan = required[1].read_text(encoding="utf-8")
    pool = required[2].read_text(encoding="utf-8")
    progression = required[3].read_text(encoding="utf-8")
    summons = required[4].read_text(encoding="utf-8")
    for fragment in ('"fushiguro"', '"okkotsu"', '"geto"', 'case "inuzuka" -> "inumaki"'):
        if fragment not in clan:
            raise RuntimeError(f"Stage 24 clan catalog fragment missing: {fragment}")
    for fragment in ("roll(RandomSource random, String clanId)", "weightedValue", "inheritedTechnique"):
        if fragment not in pool:
            raise RuntimeError(f"Stage 24 inheritance fragment missing: {fragment}")
    if "TechniquePool.roll(player.getRandom(), data.selection(\"clan\"))" not in progression:
        raise RuntimeError("Stage 24 clan-aware awakening call is missing.")
    if "shikigamiCostDiscount(data)" not in summons:
        raise RuntimeError("Stage 24 Fushiguro summon discount is missing.")
    print(f"Stage 24 patch applied ({len(patch)} bytes; SHA-256 verified; clan inheritance source present).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Apply Stage 25 technique mastery progression source patch."""
from __future__ import annotations

import base64
import hashlib
import lzma
import subprocess
import sys
import tempfile
from pathlib import Path

PATCH_PARTS = (
    ".github/patches/v10/stage25.part1.b64",
    ".github/patches/v10/stage25.part2.b64",
)
EXPECTED_PATCH_SHA256 = "fe7c584017dc52315999565e500c456530e227e387a068154e6058973931f970"

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage25_technique_mastery.py <project-root>", file=sys.stderr)
        return 2
    repo = Path(__file__).resolve().parents[2]
    root = Path(sys.argv[1]).resolve()
    encoded = "".join((repo / part).read_text(encoding="ascii").strip() for part in PATCH_PARTS)
    patch = lzma.decompress(base64.b64decode(encoded, validate=True))
    digest = hashlib.sha256(patch).hexdigest()
    if digest != EXPECTED_PATCH_SHA256:
        raise RuntimeError(f"Stage 25 patch checksum mismatch: {digest}")
    with tempfile.NamedTemporaryFile(suffix=".patch") as patch_file:
        patch_file.write(patch)
        patch_file.flush()
        subprocess.run(
            ["git", "apply", "--directory=project", "--whitespace=nowarn", patch_file.name],
            cwd=repo,
            check=True,
        )
    required = (
        root / "docs/STAGE25_TECHNIQUE_MASTERY_PROGRESSION_RU.md",
        root / "src/main/java/ru/jujutsucraft/progression/TechniqueMasteryService.java",
        root / "src/main/java/ru/jujutsucraft/combat/CombatService.java",
        root / "src/main/java/ru/jujutsucraft/combat/TechniqueAbilityService.java",
        root / "src/main/java/ru/jujutsucraft/domains/DomainService.java",\n        root / "src/main/java/ru/jujutsucraft/entities/ShikigamiService.java",
    )
    missing = [str(path.relative_to(root)) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Stage 25 source files missing: " + ", ".join(missing))
    mastery = required[1].read_text(encoding="utf-8")
    combat = required[2].read_text(encoding="utf-8")
    abilities = required[3].read_text(encoding="utf-8")
    domains = required[4].read_text(encoding="utf-8")\n    summons = required[5].read_text(encoding="utf-8")
    for fragment in ("costDiscount(int mastery)", "damageBonusPercent(int mastery)", "nextThreshold(int mastery)"):
        if fragment not in mastery:
            raise RuntimeError(f"Stage 25 mastery tier fragment missing: {fragment}")
    if "TechniqueMasteryService.add(player, 1)" not in combat:
        raise RuntimeError("Stage 25 successful skill mastery integration is missing.")
    if "TechniqueMasteryService.damageMultiplier" not in abilities:
        raise RuntimeError("Stage 25 signature ability damage integration is missing.")
    if "TechniqueMasteryService.costDiscount" not in domains:
        raise RuntimeError("Stage 25 domain cost integration is missing.")
    if "TechniqueMasteryService.add(player, 1)" not in summons:\n        raise RuntimeError("Stage 25 successful shikigami summon mastery integration is missing.")\n    print(f"Stage 25 patch applied ({len(patch)} bytes; SHA-256 verified; mastery progression source present).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

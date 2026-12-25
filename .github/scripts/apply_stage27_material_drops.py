#!/usr/bin/env python3
"""Apply Stage 27 cursed material drops and conversion economy source patch."""
from __future__ import annotations

import base64
import hashlib
import lzma
import subprocess
import sys
import tempfile
from pathlib import Path

PATCH_PARTS = (
    ".github/patches/v12/stage27.part1.b64",
    ".github/patches/v12/stage27.part2.b64",
    ".github/patches/v12/stage27.part3.b64",
)
EXPECTED_PATCH_SHA256 = "49f2554320a5a1bb40e480bdcec5de96a3a16cf659b82a1fd877b29deb206e25"

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage27_material_drops.py <project-root>", file=sys.stderr)
        return 2
    repo = Path(__file__).resolve().parents[2]
    root = Path(sys.argv[1]).resolve()
    encoded = "".join((repo / part).read_text(encoding="ascii").strip() for part in PATCH_PARTS)
    patch = lzma.decompress(base64.b64decode(encoded, validate=True))
    digest = hashlib.sha256(patch).hexdigest()
    if digest != EXPECTED_PATCH_SHA256:
        raise RuntimeError(f"Stage 27 patch checksum mismatch: {digest}")
    with tempfile.NamedTemporaryFile(suffix=".patch") as patch_file:
        patch_file.write(patch)
        patch_file.flush()
        subprocess.run(
            ["git", "apply", "--directory=project", "--whitespace=nowarn", patch_file.name],
            cwd=repo,
            check=True,
        )
    required = (
        root / "docs/STAGE27_BOSS_MATERIAL_DROPS_AND_CONVERSION_RU.md",
        root / "src/main/java/ru/jujutsucraft/tools/BossDropService.java",
        root / "src/main/java/ru/jujutsucraft/registry/ModItems.java",
        root / "src/main/java/ru/jujutsucraft/tools/CursedToolService.java",
        root / "src/main/resources/assets/jujutsucraft/textures/item/cursed_residue.png",
        root / "src/main/resources/assets/jujutsucraft/textures/item/disaster_core.png",
        root / "src/main/resources/assets/jujutsucraft/textures/item/soul_fragment.png",
        root / "src/main/resources/assets/jujutsucraft/textures/item/finger_relic.png",
    )
    missing = [str(path.relative_to(root)) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Stage 27 source/assets missing: " + ", ".join(missing))
    boss = required[1].read_text(encoding="utf-8")
    tools = required[3].read_text(encoding="utf-8")
    for fragment in ('"mahito"', '"jogo"', '"finger_curse"', "CURSED_RESIDUE"):
        if fragment not in boss:
            raise RuntimeError(f"Stage 27 boss drop fragment missing: {fragment}")
    for fragment in ("convertMaterial", "cursed_tool_tokens", "showMaterials"):
        if fragment not in tools:
            raise RuntimeError(f"Stage 27 material conversion fragment missing: {fragment}")
    print(f"Stage 27 patch applied ({len(patch)} bytes; SHA-256 verified; four material items and loot source present).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

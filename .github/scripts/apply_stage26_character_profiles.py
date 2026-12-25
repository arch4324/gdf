#!/usr/bin/env python3
"""Apply Stage 26 distinct core-character melee profiles source patch."""
from __future__ import annotations

import base64
import hashlib
import lzma
import subprocess
import sys
import tempfile
from pathlib import Path

PATCH_PARTS = (
    ".github/patches/v11/stage26.part1.b64",
    ".github/patches/v11/stage26.part2.b64",
)
EXPECTED_PATCH_SHA256 = "77db91b733446daed0cfae56b113b4bd36167066df3dc7b9249534122453e164"

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage26_character_profiles.py <project-root>", file=sys.stderr)
        return 2
    repo = Path(__file__).resolve().parents[2]
    root = Path(sys.argv[1]).resolve()
    encoded = "".join((repo / part).read_text(encoding="ascii").strip() for part in PATCH_PARTS)
    patch = lzma.decompress(base64.b64decode(encoded, validate=True))
    digest = hashlib.sha256(patch).hexdigest()
    if digest != EXPECTED_PATCH_SHA256:
        raise RuntimeError(f"Stage 26 patch checksum mismatch: {digest}")
    with tempfile.NamedTemporaryFile(suffix=".patch") as patch_file:
        patch_file.write(patch)
        patch_file.flush()
        subprocess.run(
            ["git", "apply", "--directory=project", "--whitespace=nowarn", patch_file.name],
            cwd=repo,
            check=True,
        )
    required = (
        root / "docs/STAGE26_UNIQUE_CORE_CHARACTER_COMBAT_PROFILES_RU.md",
        root / "src/main/java/ru/jujutsucraft/combat/CharacterCombatProfile.java",
        root / "src/main/java/ru/jujutsucraft/network/PlayerSync.java",
        root / "src/main/java/ru/jujutsucraft/client/ClientSorcererData.java",
        root / "src/main/java/ru/jujutsucraft/client/SorcererTerminalScreen.java",
    )
    missing = [str(path.relative_to(root)) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Stage 26 source files missing: " + ", ".join(missing))
    profile = required[1].read_text(encoding="utf-8")
    sync = required[2].read_text(encoding="utf-8")
    client = required[3].read_text(encoding="utf-8")
    screen = required[4].read_text(encoding="utf-8")
    expected = ("black_flash", "shadow_tactical", "resonance_precision", "limitless_flow",
                "copy_balance", "heavenly_restriction", "assassin", "cursed_speech",
                "core_guard", "jackpot_rhythm", "boogie_power", "ratio_precision",
                "soul_shift", "disaster_flame", "disaster_root", "disaster_tide")
    missing_profiles = [style for style in expected if style not in profile]
    if missing_profiles:
        raise RuntimeError("Stage 26 character profiles missing: " + ", ".join(missing_profiles))
    if 'tag.putString("character_id", d.characterId());' not in sync:
        raise RuntimeError("Stage 26 character ID sync is missing.")
    if 'characterId = tag.getString("character_id")' not in client:
        raise RuntimeError("Stage 26 client character ID binding is missing.")
    if "CharacterCombatProfile.forCharacter(ClientSorcererData.characterId)" not in screen:
        raise RuntimeError("Stage 26 character profile UI is missing.")
    print(f"Stage 26 patch applied ({len(patch)} bytes; SHA-256 verified; 16 distinct combat profiles present).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

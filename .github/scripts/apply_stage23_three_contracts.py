#!/usr/bin/env python3
"""Apply Stage 23 three-concurrent-contract source patch."""
from __future__ import annotations

import base64
import hashlib
import lzma
import subprocess
import sys
import tempfile
from pathlib import Path

PATCH_PARTS = (
    ".github/patches/v8/stage23.part1.b64",
    ".github/patches/v8/stage23.part2.b64",
    ".github/patches/v8/stage23.part3.b64",
)
EXPECTED_PATCH_SHA256 = "555682d7776538aae74e344a8ba034c353fc506e51a10425fedc4e0640deb65f"

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage23_three_contracts.py <project-root>", file=sys.stderr)
        return 2
    repo = Path(__file__).resolve().parents[2]
    root = Path(sys.argv[1]).resolve()
    encoded = "".join((repo / part).read_text(encoding="ascii").strip() for part in PATCH_PARTS)
    patch = lzma.decompress(base64.b64decode(encoded, validate=True))
    digest = hashlib.sha256(patch).hexdigest()
    if digest != EXPECTED_PATCH_SHA256:
        raise RuntimeError(f"Stage 23 patch checksum mismatch: {digest}")
    with tempfile.NamedTemporaryFile(suffix=".patch") as patch_file:
        patch_file.write(patch)
        patch_file.flush()
        subprocess.run(
            ["git", "apply", "--directory=project", "--whitespace=nowarn", patch_file.name],
            cwd=repo,
            check=True,
        )
    required = (
        root / "docs/STAGE23_THREE_CONCURRENT_CONTRACTS_RU.md",
        root / "src/main/java/ru/jujutsucraft/quests/QuestService.java",
        root / "src/main/java/ru/jujutsucraft/network/PlayerSync.java",
        root / "src/main/java/ru/jujutsucraft/client/ClientSorcererData.java",
        root / "src/main/java/ru/jujutsucraft/client/SorcererTerminalScreen.java",
    )
    missing = [str(path.relative_to(root)) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Stage 23 source files missing: " + ", ".join(missing))
    quest = required[1].read_text(encoding="utf-8")
    sync = required[2].read_text(encoding="utf-8")
    screen = required[4].read_text(encoding="utf-8")
    for fragment in ("ACTIVE_CONTRACT_LIMIT = 3", "quest_slot_", "activeSummary", "Update all matching slots before granting rewards"):
        if fragment not in quest:
            raise RuntimeError(f"Stage 23 QuestService fragment missing: {fragment}")
    for fragment in ('"quest_active_count"', '"quest_summary"'):
        if fragment not in sync:
            raise RuntimeError(f"Stage 23 PlayerSync fragment missing: {fragment}")
    if "АКТИВНЫЕ " not in screen or "questSummary.split" not in screen:
        raise RuntimeError("Stage 23 B-menu active contract summary is missing.")
    print(f"Stage 23 patch applied ({len(patch)} bytes; SHA-256 verified; 3-slot source integration present).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

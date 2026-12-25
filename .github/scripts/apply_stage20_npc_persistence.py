#!/usr/bin/env python3
"""Apply Stage 20 persistent NPC relationship and encounter-state implementation."""
from __future__ import annotations

import base64
import hashlib
import lzma
import subprocess
import sys
import tempfile
from pathlib import Path

PATCH_PARTS = (
    ".github/patches/v6/stage20.part1.b64",
    ".github/patches/v6/stage20.part2.b64",
)
EXPECTED_PATCH_SHA256 = "22700a4ad44ed8a71940636d0cf1eb130eeeae688b3f22a7662263dd22ec64bb"

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage20_npc_persistence.py <project-root>", file=sys.stderr)
        return 2
    repo = Path(__file__).resolve().parents[2]
    root = Path(sys.argv[1]).resolve()
    encoded = "".join((repo / part).read_text(encoding="ascii").strip() for part in PATCH_PARTS)
    patch = lzma.decompress(base64.b64decode(encoded, validate=True))
    digest = hashlib.sha256(patch).hexdigest()
    if digest != EXPECTED_PATCH_SHA256:
        raise RuntimeError(f"Stage 20 patch checksum mismatch: {digest}")
    with tempfile.NamedTemporaryFile(suffix=".patch") as patch_file:
        patch_file.write(patch)
        patch_file.flush()
        subprocess.run(
            ["git", "apply", "--directory=project", "--whitespace=nowarn", patch_file.name],
            cwd=repo,
            check=True,
        )
    npc = root / "src/main/java/ru/jujutsucraft/entities/SorcererNpc.java"
    docs = root / "docs/STAGE20_PERSISTENT_NPC_RELATIONSHIPS_RU.md"
    missing = [str(path.relative_to(root)) for path in (npc, docs) if not path.is_file()]
    if missing:
        raise FileNotFoundError("Stage 20 source files missing after patch: " + ", ".join(missing))
    source = npc.read_text(encoding="utf-8")
    for fragment in ('"JcRelationships"', '"JcCombatPhase"', "MAX_REMEMBERED_PLAYERS = 64"):
        if fragment not in source:
            raise RuntimeError(f"Stage 20 persistence source fragment missing: {fragment}")
    print(f"Stage 20 patch applied ({len(patch)} bytes; SHA-256 verified; required source present).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

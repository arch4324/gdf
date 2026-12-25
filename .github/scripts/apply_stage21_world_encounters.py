#!/usr/bin/env python3
"""Apply Stage 21 persistent, weighted world encounter implementation."""
from __future__ import annotations

import base64
import hashlib
import lzma
import subprocess
import sys
import tempfile
from pathlib import Path

PATCH_PARTS = (
    ".github/patches/v7/stage21.part1.b64",
    ".github/patches/v7/stage21.part2.b64",
)
EXPECTED_PATCH_SHA256 = "f68d77222c3d4e44a5683746c75fa3d5b95c8aa9212f39a5c90a1ce87f2425ef"

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage21_world_encounters.py <project-root>", file=sys.stderr)
        return 2
    repo = Path(__file__).resolve().parents[2]
    root = Path(sys.argv[1]).resolve()
    encoded = "".join((repo / part).read_text(encoding="ascii").strip() for part in PATCH_PARTS)
    patch = lzma.decompress(base64.b64decode(encoded, validate=True))
    digest = hashlib.sha256(patch).hexdigest()
    if digest != EXPECTED_PATCH_SHA256:
        raise RuntimeError(f"Stage 21 patch checksum mismatch: {digest}")
    with tempfile.NamedTemporaryFile(suffix=".patch") as patch_file:
        patch_file.write(patch)
        patch_file.flush()
        subprocess.run(
            ["git", "apply", "--directory=project", "--whitespace=nowarn", patch_file.name],
            cwd=repo,
            check=True,
        )
    service = root / "src/main/java/ru/jujutsucraft/events/RandomEncounterService.java"
    docs = root / "docs/STAGE21_PERSISTENT_WEIGHTED_WORLD_ENCOUNTERS_RU.md"
    missing = [str(path.relative_to(root)) for path in (service, docs) if not path.is_file()]
    if missing:
        raise FileNotFoundError("Stage 21 source files missing after patch: " + ", ".join(missing))
    source = service.read_text(encoding="utf-8")
    for fragment in ('"world_event_ready_at"', '"world_event_last_id"', 'COOLDOWN_TICKS = 20L * 180L'):
        if fragment not in source:
            raise RuntimeError(f"Stage 21 source fragment missing: {fragment}")
    print(f"Stage 21 patch applied ({len(patch)} bytes; SHA-256 verified; required source present).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Apply Stage 17 signature-technique source implementation."""
from __future__ import annotations

import base64
import hashlib
import lzma
import subprocess
import sys
import tempfile
from pathlib import Path

PATCH_PARTS = (
    ".github/patches/v3/stage17.part1.b64",
    ".github/patches/v3/stage17.part2.b64",
    ".github/patches/v3/stage17.part3.b64",
)
EXPECTED_PATCH_SHA256 = "c81965595a32ee892683936fd7dbcf8a3c60864774af2bb34dc4dd25ef88d5f5"

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage17_signature_abilities.py <project-root>", file=sys.stderr)
        return 2

    repo = Path(__file__).resolve().parents[2]
    root = Path(sys.argv[1]).resolve()
    encoded = "".join((repo / part).read_text(encoding="ascii").strip() for part in PATCH_PARTS)
    patch = lzma.decompress(base64.b64decode(encoded, validate=True))
    digest = hashlib.sha256(patch).hexdigest()
    if digest != EXPECTED_PATCH_SHA256:
        raise RuntimeError(f"Stage 17 patch checksum mismatch: {digest}")

    with tempfile.NamedTemporaryFile(suffix=".patch") as patch_file:
        patch_file.write(patch)
        patch_file.flush()
        subprocess.run(
            ["git", "apply", "--directory=project", "--whitespace=nowarn", patch_file.name],
            cwd=repo,
            check=True,
        )

    required = (
        root / "src/main/java/ru/jujutsucraft/combat/TechniqueAbilityService.java",
        root / "docs/STAGE17_TECHNIQUE_SIGNATURE_ABILITIES_RU.md",
    )
    missing = [str(path.relative_to(root)) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Stage 17 source files missing after patch: " + ", ".join(missing))

    print(f"Stage 17 patch applied ({len(patch)} bytes; SHA-256 verified; required files present).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

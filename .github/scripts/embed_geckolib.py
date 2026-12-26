#!/usr/bin/env python3
"""Embed GeckoLib 4.9.6 into JUJUTSU CRAFT using NeoForge Jar-in-Jar."""
from __future__ import annotations
import hashlib
import re
import sys
import zipfile
from pathlib import Path

COORD = "curse.maven:geckolib-388172:9939003"
VERSION_RANGE = "[9939003]"

def fail(message: str) -> None:
    raise SystemExit("GECKOLIB EMBEDDING ERROR: " + message)

def patch(project: Path) -> None:
    gradle = project / "build.gradle"
    metadata = project / "src/main/resources/META-INF/neoforge.mods.toml"
    if not gradle.is_file() or not metadata.is_file():
        fail(f"expected build.gradle and neoforge.mods.toml under {project}")
    source = gradle.read_text(encoding="utf-8")
    if COORD not in source:
        fail(f"expected existing GeckoLib dependency not found: {COORD}")
    if "jarJar(" in source and COORD in source:
        print("Jar-in-Jar declaration already exists; leaving build.gradle unchanged.")
    else:
        lines = source.splitlines()
        kept = []
        removed = 0
        for line in lines:
            if COORD in line:
                removed += 1
                continue
            kept.append(line)
        if removed == 0:
            fail("could not isolate existing GeckoLib dependency line safely")
        source = "\n".join(kept) + "\n"
        match = re.search(r"(?m)^([ \t]*)dependencies\s*\{", source)
        if not match:
            fail("no top-level dependencies { block found in build.gradle")
        indent = match.group(1) + "    "
        declaration = (
            f'{indent}jarJar(implementation("{COORD}")) {{\n'
            f'{indent}    version {{ strictly \'{VERSION_RANGE}\' }}\n'
            f'{indent}}}\n'
        )
        pos = match.end()
        source = source[:pos] + "\n" + declaration + source[pos:]
        gradle.write_text(source, encoding="utf-8")
        print("Replaced external GeckoLib dependency with a pinned Jar-in-Jar dependency.")

    toml = metadata.read_text(encoding="utf-8")
    blocks = re.split(r"(?=^\\[\\[)", toml, flags=re.MULTILINE)
    gecko_blocks = [b for b in blocks if re.search(r'(?m)^modId\\s*=\\s*["\\']geckolib["\\']', b)]
    if not gecko_blocks:
        props = {}
        prop_file = project / "gradle.properties"
        if prop_file.exists():
            for line in prop_file.read_text(encoding="utf-8").splitlines():
                if "=" in line and not line.lstrip().startswith("#"):
                    k, v = line.split("=", 1)
                    props[k.strip()] = v.strip()
        mod_id = props.get("mod_id") or props.get("modId")
        if not mod_id:
            fail("could not determine mod_id to declare required GeckoLib dependency")
        toml += (
            f"\n[[dependencies.{mod_id}]]\n"
            'modId="geckolib"\n'
            'type="required"\n'
            'versionRange="[4.9.6,)"\n'
            'ordering="AFTER"\n'
            'side="BOTH"\n'
        )
        metadata.write_text(toml, encoding="utf-8")
        print("Added required GeckoLib 4.9.6 mod dependency metadata.")
    else:
        if not any(re.search(r'(?m)^type\\s*=\\s*["\\']required["\\']', b) for b in gecko_blocks):
            fail("existing GeckoLib metadata dependency is not marked required")
        print("Required GeckoLib dependency metadata already exists.")

def verify(jar_path: Path) -> None:
    if not jar_path.is_file():
        fail(f"built mod JAR not found: {jar_path}")
    with zipfile.ZipFile(jar_path) as outer:
        names = outer.namelist()
        nested = [n for n in names if n.startswith("META-INF/jarjar/") and n.endswith(".jar")]
        if not nested:
            fail("no nested JAR found under META-INF/jarjar/")
        found = []
        for name in nested:
            data = outer.read(name)
            import io
            try:
                with zipfile.ZipFile(io.BytesIO(data)) as inner:
                    inner_names = set(inner.namelist())
                    license_ok = any(n.upper().endswith("GECKOLIB_LICENSE") for n in inner_names)
                    toml_names = [n for n in inner_names if n.endswith("neoforge.mods.toml")]
                    mod_ok = False
                    for tn in toml_names:
                        content = inner.read(tn).decode("utf-8", "replace")
                        if re.search(r'(?m)^modId\\s*=\\s*["\\']geckolib["\\']', content):
                            mod_ok = True
                    if license_ok and mod_ok:
                        found.append((name, len(data)))
            except zipfile.BadZipFile:
                continue
        if len(found) != 1:
            fail(f"expected exactly one embedded GeckoLib JAR with its license and mod metadata; found {len(found)}")
        name, size = found[0]
        digest = hashlib.sha256(jar_path.read_bytes()).hexdigest()
        print(f"PASS: embedded GeckoLib verified at {name} ({size:,} bytes)")
        print(f"PASS: outer mod JAR SHA-256 {digest}; size {jar_path.stat().st_size:,} bytes")

if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--verify":
        verify(Path(sys.argv[2]))
    elif len(sys.argv) == 2:
        patch(Path(sys.argv[1]))
    else:
        fail("usage: embed_geckolib.py <project-dir> | --verify <mod.jar>")

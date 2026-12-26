#!/usr/bin/env python3
"""Embed GeckoLib 4.9.6 into JUJUTSU CRAFT using NeoForge Jar-in-Jar."""
from __future__ import annotations
import hashlib
import io
import sys
import zipfile
from pathlib import Path

COORD = "curse.maven:geckolib-388172:9939003"
VERSION_RANGE = "[9939003]"

def fail(message: str) -> None:
    raise SystemExit("GECKOLIB EMBEDDING ERROR: " + message)

def dependency_sections(text: str) -> list[str]:
    sections: list[str] = []
    current: list[str] = []
    for line in text.splitlines():
        if line.strip().startswith("[["):
            if current:
                sections.append("\n".join(current))
            current = [line]
        elif current:
            current.append(line)
    if current:
        sections.append("\n".join(current))
    return sections

def has_geckolib_required_dependency(text: str) -> bool:
    for section in dependency_sections(text):
        lines = [line.strip() for line in section.splitlines()]
        if any(line.startswith("modId") and '"geckolib"' in line for line in lines):
            return any(line.startswith("type") and '"required"' in line for line in lines)
    return False

def patch(project: Path) -> None:
    gradle = project / "build.gradle"
    meta_dir = project / "src/main/resources/META-INF"
    candidates = list(project.rglob("neoforge.mods.toml")) + list(project.rglob("mods.toml"))
    metadata = next((path for path in candidates if path.is_file()), None)
    if not gradle.is_file():
        fail(f"build.gradle not found under {project}")
    if metadata is None:
        discovered = [str(path.relative_to(project)) for path in project.rglob("*.toml")]
        fail(f"NeoForge mod metadata file not found; TOML files discovered: {discovered}")
    source = gradle.read_text(encoding="utf-8")
    if COORD not in source:
        fail(f"expected existing GeckoLib dependency not found: {COORD}")
    declaration_start = f'jarJar(implementation("{COORD}"))'
    if declaration_start in source:
        print("Jar-in-Jar declaration already exists; leaving build.gradle unchanged.")
    else:
        kept = []
        removed = 0
        for line in source.splitlines():
            if COORD in line:
                removed += 1
            else:
                kept.append(line)
        if removed == 0:
            fail("could not isolate existing GeckoLib dependency line safely")
        source = "\n".join(kept) + "\n"
        dep_index = source.find("dependencies {")
        if dep_index < 0:
            fail("no dependencies { block found in build.gradle")
        pos = source.find("{", dep_index) + 1
        indent = "    "
        declaration = (
            f'\n{indent}jarJar(implementation("{COORD}")) {{\n'
            f'{indent}    version {{ strictly \'{VERSION_RANGE}\' }}\n'
            f'{indent}}}\n'
        )
        source = source[:pos] + declaration + source[pos:]
        gradle.write_text(source, encoding="utf-8")
        print("Replaced external GeckoLib dependency with a pinned Jar-in-Jar dependency.")

    toml = metadata.read_text(encoding="utf-8")
    if has_geckolib_required_dependency(toml):
        print("Required GeckoLib dependency metadata already exists.")
    else:
        if any('"geckolib"' in line and line.strip().startswith("modId") for line in toml.splitlines()):
            fail("GeckoLib dependency exists but is not marked required")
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

def verify(jar_path: Path) -> None:
    if not jar_path.is_file():
        fail(f"built mod JAR not found: {jar_path}")
    with zipfile.ZipFile(jar_path) as outer:
        nested = [n for n in outer.namelist() if n.startswith("META-INF/jarjar/") and n.endswith(".jar")]
        if not nested:
            fail("no nested JAR found under META-INF/jarjar/")
        found = []
        for name in nested:
            try:
                with zipfile.ZipFile(io.BytesIO(outer.read(name))) as inner:
                    inner_names = set(inner.namelist())
                    license_ok = any(n.upper().endswith("GECKOLIB_LICENSE") for n in inner_names)
                    mod_ok = False
                    for toml_name in (n for n in inner_names if n.endswith("neoforge.mods.toml")):
                        content = inner.read(toml_name).decode("utf-8", "replace")
                        if any(line.strip().startswith("modId") and '"geckolib"' in line for line in content.splitlines()):
                            mod_ok = True
                    if license_ok and mod_ok:
                        found.append((name, len(outer.read(name))))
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

#!/usr/bin/env python3
"""Set the Notas version everywhere it is written down.

Usage: set-version.py [<version>]

With a version: writes it to Cargo.toml, Cargo.lock and snap/snapcraft.yaml.
Without one: uses the version already in Cargo.toml, so CI snaps are never
labelled with a stale snapcraft.yaml version.

Cargo.lock matters because snapcraft's rust plugin builds with --locked, which
fails if the lockfile disagrees with Cargo.toml. Fails loudly, writing nothing,
if any expected line isn't found.
"""
import pathlib
import re
import sys

if len(sys.argv) > 2:
    sys.exit(__doc__)

cargo_toml = pathlib.Path("Cargo.toml").read_text()
if len(sys.argv) == 2:
    version = sys.argv[1]
else:
    m = re.search(r'(?m)^version = "([^"]+)"', cargo_toml)
    if not m:
        sys.exit("Cargo.toml: no version found")
    version = m.group(1)
if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
    sys.exit(f"bad version: {version}")

EDITS = {
    "Cargo.toml": r'(\A\[package\]\nname = "notas"\nversion = ")[^"]+(")',
    "Cargo.lock": r'(?m)(^name = "notas"\nversion = ")[^"]+(")',
    "snap/snapcraft.yaml": r"(?m)(^version: ')[^']+(')",
}
results = {}
for name, pattern in EDITS.items():
    text = pathlib.Path(name).read_text()
    text, n = re.subn(pattern, rf"\g<1>{version}\g<2>", text)
    if n != 1:
        sys.exit(f"{name}: expected one version line, found {n}; update this script")
    results[name] = text
for name, text in results.items():
    pathlib.Path(name).write_text(text)
print(f"Version set to {version} in {', '.join(results)}")

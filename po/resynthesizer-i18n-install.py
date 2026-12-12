#!/usr/bin/env python3
"""Cross-platform Meson install script for Resynthesizer GIMP 3 translations.

Compiles each po/*.po file with msgfmt into resynthesizer3.mo and copies it
into <gimp-plugin-dir>/<plugin>/locale/<lang>/LC_MESSAGES/resynthesizer3.mo
for all installed plugins in the suite.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

PLUGINS = [
    "resynthesizer",
    "plug-in-heal-selection",
    "plug-in-heal-transparency",
    "plug-in-uncrop",
    "plug-in-map-style",
    "plug-in-render-texture",
    "plug-in-resynth-fill-pattern",
    "plug-in-resynth-controls",
]


def main() -> int:
    msgfmt = shutil.which("msgfmt")
    if not msgfmt:
        print("ERROR: msgfmt from GNU gettext is not available on PATH.", file=sys.stderr)
        return 1

    if len(sys.argv) < 2:
        print("ERROR: expected LIBDIR argument from meson.build.", file=sys.stderr)
        return 1

    libdir = sys.argv[1]
    destdir_prefix = Path(os.environ["MESON_INSTALL_DESTDIR_PREFIX"])
    source_root = Path(os.environ["MESON_SOURCE_ROOT"])
    build_root = Path(os.environ["MESON_BUILD_ROOT"])

    gimp_plugin_dir = destdir_prefix / libdir / "gimp" / "3.0" / "plug-ins"
    po_dir = source_root / "po"
    temp_mo = build_root / "resynthesizer3.mo"

    po_files = sorted(po_dir.glob("*.po"))
    if not po_files:
        print(f"WARNING: no .po files found in {po_dir}", file=sys.stderr)
        return 0

    print(f"Installing Resynthesizer translations into: {gimp_plugin_dir}")

    for po_file in po_files:
        lang = po_file.stem
        print(f"  Compiling and installing '{lang}'...")
        subprocess.run(
            [msgfmt, "-o", str(temp_mo), str(po_file)],
            check=True,
        )
        for plugin in PLUGINS:
            target_dir = gimp_plugin_dir / plugin / "locale" / lang / "LC_MESSAGES"
            target_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(temp_mo, target_dir / "resynthesizer3.mo")

    if temp_mo.exists():
        temp_mo.unlink()

    print("Finished installing translations for resynthesizer suite.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

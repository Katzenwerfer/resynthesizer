---
trigger: model_decision
description: Apply when editing po/ files, meson.build plugin lists, or resolving upstream rebase conflicts involving po/resynthesizer-i18n-install.sh or po/resynthesizer-i18n-install.py.
---

# Windows i18n Install Script Rules (`po/resynthesizer-i18n-install.py`)

## Why This Python Port Exists
- Upstream's `po/resynthesizer-i18n-install.sh` fails under native Windows Meson (`WinError 193` when executing a `#!/bin/sh` script directly via `meson.add_install_script`) and has shell portability issues (`return 1` outside a function, unquoted paths).
- `po/resynthesizer-i18n-install.py` replaces the `meson.add_install_script(...)` target in `po/meson.build` using only Python 3's standard library + `msgfmt`, so it runs identically on Windows, Linux, and macOS.

## Parity & Sync Rules
1. **Keep `PLUGINS` synced with `meson.build`**: Whenever upstream adds, removes, or renames entries in root `meson.build` (`resynthesizer_plugin_names`, e.g., porting `plug-in-resynth-enlarge` or `plug-in-resynth-sharpen`), update `PLUGINS` in `po/resynthesizer-i18n-install.py` to match `"resynthesizer"` plus every entry in `resynthesizer_plugin_names`.
2. **Port upstream `.sh` behavior changes**: If upstream updates `po/resynthesizer-i18n-install.sh` or `po/meson.build` (such as changing the target install directory layout, gettext domain `resynthesizer3.mo`, or arguments passed to `add_install_script`), mirror those exact changes in `po/resynthesizer-i18n-install.py`.
3. **Preserve cross-platform implementation**: Keep `po/resynthesizer-i18n-install.py` free of third-party Python dependencies and shell calls. Use `pathlib.Path`, `shutil.which("msgfmt")`, `subprocess.run(..., check=True)`, and Meson's `MESON_INSTALL_DESTDIR_PREFIX`, `MESON_SOURCE_ROOT`, and `MESON_BUILD_ROOT` environment variables, discovering `po/*.po` dynamically.
4. **Drop cleanly if upstream fixes Windows i18n natively**: If upstream replaces `po/resynthesizer-i18n-install.sh` with a Windows-compatible solution (e.g., their own Python script or native Meson i18n install), drop our `po/resynthesizer-i18n-install.py` commit and `po/meson.build` change during rebase rather than maintaining duplicate logic.
5. **Verify after edits**: Run `python -m py_compile po/resynthesizer-i18n-install.py` (removing `po/__pycache__` afterward) and confirm CI stages `len(PLUGINS) × count(po/*.po)` `.mo` files.

---
trigger: always_on
description: Fork branch layout, upstream rebase workflow, and Windows CI invariants for Katzenwerfer/resynthesizer.
---

# Fork & Upstream Rebase Rules (`Katzenwerfer/resynthesizer`)

## Branch Topology
- **`resynthesizer3`** is a clean, unmodified mirror of `upstream/resynthesizer3`. Never commit fork-specific changes to it. (`master` has been deleted from `origin` and is not maintained in this fork.)
- **`windows-ci`** holds all fork-specific commits (`.github/workflows/windows-build.yaml`, `po/` Windows i18n fix, and `.agents/`) on top of `upstream/resynthesizer3`.

## Rebasing `windows-ci` onto `upstream/resynthesizer3`
1. Refresh upstream and fast-forward the mirror branch first:
   ```powershell
   git fetch upstream --prune
   git checkout resynthesizer3
   git merge --ff-only upstream/resynthesizer3
   git push origin resynthesizer3
   ```
2. Rebase `windows-ci` onto `upstream/resynthesizer3`:
   ```powershell
   git checkout windows-ci
   git rebase upstream/resynthesizer3
   ```
3. After resolving conflicts and verifying, push with `--force-with-lease` (never bare `--force`):
   ```powershell
   git push --force-with-lease origin windows-ci
   ```
4. Never rewrite or force-push already published `v*` release tags.

## Conflict Resolution Invariants
- **`.github/workflows/windows-build.yaml`**: Preserve this fork's Windows build design unless upstream adopts an equivalent or better solution:
  - MSYS2 **`CLANG64`** toolchain (matches official GIMP 3.0 Windows builds; avoids `libgcc_s_seh-1.dll`).
  - **Portable `.zip` only** (plugin folders directly at the ZIP root; no Inno Setup `.exe`).
  - Default Meson options: `-Dbuildtype=release`, `-Dsynth-threaded=true`, `-Dinstall-translations=true`, with `workflow_dispatch` boolean overrides.
  - Triggers: `workflow_dispatch` (manual) and `push` of `v*` tags (`permissions: contents: write` + `softprops/action-gh-release@v2`).
- **`.github/workflows/ubuntu-build.yaml`**: Intentionally deleted on `windows-ci` (not used in this fork); keep it deleted if upstream modifies it during a rebase.
- **`po/` i18n script**: Follow the `.agents/rules/windows-i18n-script.md` rule when resolving conflicts or syncing plugin lists.

## Post-Rebase Verification
1. Confirm `git log --oneline upstream/resynthesizer3..windows-ci` lists only intended fork commits.
2. Verify `po/resynthesizer-i18n-install.py` parity with `meson.build` and `po/resynthesizer-i18n-install.sh`.
3. After pushing `windows-ci`, manually trigger the **Windows Build** GitHub Action via `workflow_dispatch` and confirm it passes, `objdump -p` shows no unexpected GCC runtime DLLs, and staged `.mo` count equals `len(PLUGINS) × count(po/*.po)`.

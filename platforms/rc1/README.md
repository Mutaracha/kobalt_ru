# RC1 profile — registered base, series not re-targeted

**Upstream:** `v1.0-RC.1` = `8fe1ec9f22a6c43fc76c897f30f24f827e156d05`
(annotated tag `6946393…`; on 2026-12-28 the same commit is `refs/heads/main`).
**Previous base:** `v1.0-beta.12` = `288a2bdb7bb4019a6ee005e9c461b4933c4aa8cc`
(`platforms/beta12`), 869 commits behind RC1.
**Plan:** [doc/reports/rc1-migration-plan.md](../../doc/reports/rc1-migration-plan.md).
**Measured drift:** [`migration.json`](migration.json).

## State

| | |
|---|---|
| `series.json` | pins RC1; `010-ru-localization` and `020-build-integration` **prepared**, the rest `planned` |
| patches | two files: `patches/010-ru-localization.patch` (RU layer, from beta.12 layer 010) and `patches/020-build-integration.patch` (from beta.12 layer 060). Both apply cleanly to a pristine RC1 tree, in that order |
| export | `python3 scripts/prepare_source.py --version rc1` → RC1 + the prepared layers in `build/source-rc1/` |
| not migrated | `030-reader-ui` (RC1 rewrote the reader: 37 files / 92 conflict hunks — inventory in [the journal](../../doc/reports/rc1-migration-journal.md)) and the four FB2 layers, which move to the container model instead ([fb2-chapter-cache.md](../../doc/reports/fb2-chapter-cache.md)) |
| verification | applies cleanly + path/consistency check. **Not compiled**: there is no Qt/CMake toolchain in the working sandbox; the `rc1` CI lane is added once 030 lands |
| device baseline | still **beta.12** (patch 070 v14); nothing here is shippable |

RC1 numbering differs from beta.12: `020-build-integration` is the old `060`,
and `040`–`070` correspond to beta.12 `020`/`040`/`050`/`070`.

`load_series` requires `ready`/`prepared` layers to form an ordered prefix, so a
planned-only series is valid and `apply_to(..., ready_only=True)` applies
nothing. Flip a layer to `prepared` only when its patch file exists, applies to
"RC1 + preceding layers" and its `sha256` is recorded here.

## What the audit says

`python3 platforms/rc1/audit.py --output build/rc1-audit` probes every beta.12
patch against a pristine RC1 archive. Today:

- `010` fails on `src/app/reader/controllers/text_presets_controller.cpp`
  (moved to `src/app/reader/settings/`) and on `src/assets/font_catalog.cpp`
  (context drift);
- `020` fails on `src/engine/blaze/adapter/column_view.h` (context drift);
- `030`, `040`, `050`, `060`, `070` fail the same way.

Of the 349 `diff --git` entries in the series, 254 touch files that exist in
beta.12: 202 entries (146 unique files) drifted, 36 entries (34 files) moved or
were removed, 16 are untouched; the remaining 95 entries create files the fork
owns. Numbers per patch and per area, and the full move map, are in
[`migration.json`](migration.json).

## How to re-target (short form)

1. `python3 scripts/prepare_source.py --version rc1` → `build/source-rc1`.
2. Take `platforms/beta12/patches/010-…patch`, apply it to that tree with
   `git apply`, fix the paths/context from `migration.json`, then regenerate the
   patch from the pristine base and drop it in `platforms/rc1/patches/`.
3. Set the layer to `prepared` with `path`, `sha256` and `validation` in
   [`series.json`](series.json).
4. Repeat `020` → `070` in order, each against "RC1 + preceding layers".
5. `platforms/rc1/audit.py` must report `clean` for every layer before the RC1
   build lanes are added (plan §4, step 6).

The beta.12 series stays canonical for the device until RC1 passes acceptance;
a fix that lands in beta.12 after the re-base starts is replayed here, not
copied blindly.

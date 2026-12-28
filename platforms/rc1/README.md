# RC1 profile — prepared prefix, full series not accepted

Current workflow: [AGENTS-rc1.md](../../AGENTS-rc1.md). The RC1 series and its
patches are the source for current implementation and EPUB/FB2 analysis; beta 12
is historical/device baseline only.

**Upstream:** `v1.0-RC.1` = `8fe1ec9f22a6c43fc76c897f30f24f827e156d05`
(annotated tag `6946393…`; on 2026-12-28 the same commit is `refs/heads/main`).
**Previous base:** `v1.0-beta.12` = `288a2bdb7bb4019a6ee005e9c461b4933c4aa8cc`
(`platforms/beta12`), 869 commits behind RC1.
**Plan:** [doc/reports/rc1-migration-plan.md](../../doc/reports/rc1-migration-plan.md).
**Measured drift:** [`migration.json`](migration.json). Its `measured` and
`apply_check` sections are historical beta12→RC1 evidence; `historical_snapshot`
retains superseded hashes. The `migrated` patch records mirror the current
prepared-prefix statuses, hashes and byte sizes. `series.json` remains
authoritative for current status.

## State

| | |
|---|---|
| `series.json` | pins RC1; `010-ru-localization`, `020-build-integration` and `030-reader-ui` **prepared**, the rest `planned` |
| patches | three files: `patches/010-ru-localization.patch` (RU layer, from beta.12 layer 010), `patches/020-build-integration.patch` (from beta.12 layer 060) and `patches/030-reader-ui.patch` (reader UI, incl. comics *integration* points). The current `rc1.yml` verifies their ordered apply chain against pristine RC1 |
| export | `python3 scripts/prepare_source.py --version rc1` → RC1 + the prepared layers in `build/source-rc1/`; this is a partial export, not a candidate |
| not migrated | `040-comics-epub` — **RC1 has no comics code at all**, so the fork's EPUB comics reader is its own layer (≈1 014 lines + appearance key + tests; journal §8); it is *not* part of the FB2 exclusion. FB2 layers `050`–`080` move to the container model instead ([implementation inventory](../../doc/reports/fb2-implementation-inventory.md)) |
| verification | current-series hash/prefix/apply check (`rc1.yml` via `verify_series.py`); compilation and selected tests run in `rc1-build.yml` (Kobo Qt5 package + `check-package`) and `rc1-desktop.yml` (selected desktop tests, `--no-tests=error`) lanes |
| device baseline | still **beta.12** (patch 070 v14); nothing here is shippable |

RC1 numbering differs from beta.12: `020-build-integration` is the old `060`;
`040-comics-epub` has **no** beta.12 counterpart (it is the comics part of
beta.12 `020-fb2-engine-core`, split out because RC1 dropped comics); and
`050`–`080` correspond to beta.12 `020`/`040`/`050`/`070`.

`load_series` requires `ready`/`prepared` layers to form an ordered prefix, so a
planned-only series is valid and `apply_to(..., ready_only=True)` applies
nothing. Flip a layer to `prepared` only when its patch file exists, applies to
"RC1 + preceding layers" and its `sha256` is recorded here.

## Current-series verification and the historical probe

Use `python3 platforms/rc1/verify_series.py --report build/rc1-series-report.json`
for the current `platforms/rc1/series.json`. It checks the RC1 lock, hashes and
prepared prefix and applies that prefix to a temporary pristine RC1 tree. A pass
is not a build or device acceptance.

The separate historical command
`python3 platforms/rc1/audit.py --output build/rc1-audit` probes every beta.12
patch against a pristine RC1 archive. It does **not** audit the current RC1
series; its old report is migration evidence only. The recorded probe result was:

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
4. Repeat `020` → `080` in order, each against "RC1 + preceding layers"
   (`040-comics-epub` comes before the FB2 layers).
5. Run `platforms/rc1/verify_series.py` after each prepared layer is added. The
   historical beta.12 `audit.py` probe is not a gate for the current RC1 series.
   Native tests and package/device gates remain separate.

The beta.12 series stays the historical device baseline until RC1 passes
acceptance; a fix that lands in beta.12 after the re-base starts is replayed here,
not copied blindly. `series.json` is authoritative for current status and hashes;
older migration notes may lag behind it.

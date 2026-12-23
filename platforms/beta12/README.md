# Beta 12 platform profile

This profile re-bases the Kobalt RU fork onto upstream `v1.0-beta.12`
(commit `288a2bdb7bb4019a6ee005e9c461b4933c4aa8cc`).

## Status

**Retargeted, CI-green, fork behaviour accepted on device.** The patch series
is seven patches (`010`→`070`) and applies cleanly to the beta.12 base; all
entries in [`series.json`](series.json) are `ready` with verified SHA-256. The
tail that used to follow `070` (search wait, rotation settle chain, whole-book
count, hybrid diagnostics) is folded into the patches that own those files, so
no file of the series is patched twice —
[`doc/reports/beta12-series-audit.md`](../../doc/reports/beta12-series-audit.md).

CI is green on three lanes: audit gate, desktop fork tests and the qt5 device
package. The package lanes decide by build input, not by path alone:
[`series.json`](series.json) keeps the patch order, paths, statuses and hashes
next to the measurement prose, so `beta12-build.yml` and `beta12-desktop.yml`
compare its [build projection](../../scripts/series_build_inputs.py) — upstream,
policy and `id path status sha256` per patch, in order — with the commit before
the push and skip the compile when only the prose moved. Every other allowed
path still builds on its own; the audit gate keeps running because it validates
the series itself.

Device status: gate 7 (return title), gate 8 (fonts after the font-identity
change), the Hybrid checklist block 1 (including the search right after
opening) and the comics rotation fix are accepted on device. The remaining
queue item is FB2 performance by measurement; see
[`FB2_FORK_PLAN.md`](../../FB2_FORK_PLAN.md).

## Migration plan

See [`doc/reports/beta12-migration-plan.md`](../../doc/reports/beta12-migration-plan.md)
for the patch-by-patch assessment, the path migration map, and the phased
re-base roadmap. Verification findings live in the report linked above;
work queue and next action in [`FB2_FORK_PLAN.md`](../../FB2_FORK_PLAN.md).

## Key findings

- **413 upstream commits** between beta.11 and beta.12 (1 434 files changed);
  the source tree was reorganized (`platforms/` → `src/hosts/`,
  `tests/model/` → `tests/unit/`, `platforms/*.cmake` → `cmake/`), so beta.11
  patches do not apply directly and were re-targeted commit-by-commit.
- **Patch 080's bookmark-store regex fix carries forward unchanged** — upstream
  beta.12 still has the `^[0-9a-f]{64}$`-only regex with byte-identical context.
- **Patch 081 is upstream-absorbed** — commit `6ae995c7f` added an identical
  `layoutFontChecksum()`; its content is folded into `040`/`050`.
- **Fork attribution:** commit `288a2bd` ("Rules for forks") asks forks to
  identify themselves; decision 21.12.2026 — the About screen already shows the
  fork name and build date, a separate attribution patch is not made.

## Patches

| Patch | Content | Status |
|---|---|---|
| `010-ru-localization` | RU strings, fonts, locale | ready |
| `020-fb2-engine-core` | FB2/comics engine | ready (findings D12, D13 resolved) |
| `030-reader-ui` | reader UI, controls, whole-book search wait | ready (findings D1, D2, D3, D5, D6, D9, D11 resolved) |
| `040-fb2-binary-access` | binary FB2 access | ready |
| `050-fb2-gate-telemetry` | fingerprint gate, telemetry, rotation settle chain | ready |
| `060-build-integration` | CMake/packaging/CI | ready (findings D4, D8, D10) |
| `070-fb2-optimizations` | search/hash optimizations, whole-book count, hybrid diagnostics | ready (finding D13 resolved) |

`080` (CRC-32 fingerprint) is merged into `040`/`050`, `081` is
upstream-absorbed, attribution is closed by decision. Machine-readable status:
[`migration.json`](migration.json) (`device-checks-accepted`).

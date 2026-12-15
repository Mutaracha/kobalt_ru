# Beta 12 platform profile

This profile re-bases the Kobalt RU fork onto upstream `v1.0-beta.12`
(commit `288a2bdb7bb4019a6ee005e9c461b4933c4aa8cc`).

## Status

**Retargeted, CI-green, code-verified with open findings — not
device-accepted.** The patch series (`010`→`070`, 7 patches) applies cleanly
to the beta.12 base; all entries in [`series.json`](series.json) are `ready`
with verified SHA-256. CI is green (`8419a4c`: qt5 build + audit gate), but
the qt5 lane runs only `pewter.qt5-refresh` and its artifacts are marked
UNVERIFIED — there is no beta.12 desktop test lane yet (see finding D8).

A full code verification against the tested beta.11 series is recorded in
[`doc/reports/beta12-fork-verification.md`](../../doc/reports/beta12-fork-verification.md):
13 open findings (D1–D13) with confirmed mechanisms and proposed remedies,
including a wrong `comicOffset` formula in `020` (D12) and lost search gates
in `070` (D13). No remedy has been applied yet.

Device status: build `8419a4c` launches on device; acceptance testing has
not started. The **beta.11 profile** (`platforms/beta11/`) remains the
active, device-accepted build.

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
- **New requirement:** commit `288a2bd` ("Rules for forks") mandates README and
  About-screen fork attribution (planned patch `090`, not started).

## Patches

| Patch | Content | Status |
|---|---|---|
| `010-ru-localization` | RU strings, fonts, locale | ready |
| `020-fb2-engine-core` | FB2/comics engine | ready (finding D12, D13) |
| `030-reader-ui` | reader UI and controls | ready (findings D1, D2, D3, D5, D6, D9, D11) |
| `040-fb2-binary-access` | binary FB2 access | ready |
| `050-fb2-gate-telemetry` | fingerprint gate + telemetry | ready |
| `060-build-integration` | CMake/packaging/CI | ready (findings D4, D8, D10) |
| `070-fb2-optimizations` | search/hash optimizations | ready (finding D13) |

`080` is merged into `040`/`050`, `081` is upstream-absorbed, `090`
(fork attribution) is still open. Machine-readable status:
[`migration.json`](migration.json) (`compile-verified-findings-open`).

# Beta 12 platform profile

This profile re-bases the Kobalt RU fork onto upstream `v1.0-beta.12`
(commit `288a2bdb7bb4019a6ee005e9c461b4933c4aa8cc`).

## Status

**Audit-only — not installable.** The patch series is empty (`status: planned`).
No beta.11 patch (010–081) applies cleanly to the beta.12 base because of the
beta.12 source-tree reorganization (`platforms/` → `src/hosts/`, `tests/model/`
→ `tests/unit/`, `platforms/*.cmake` → `cmake/`). Each patch must be
re-targeted and re-validated in CI before this profile produces a build.

The **beta.11 profile** (`platforms/beta11/`) remains the active, known-good
build.

## Migration plan

See [`doc/reports/beta12-migration-plan.md`](../../doc/reports/beta12-migration-plan.md)
for the full patch-by-patch assessment, the path migration map, and the phased
re-base roadmap.

## Key findings

- **413 upstream commits** between beta.11 and beta.12 (1 434 files changed).
- **Patch 080's bookmark-store regex fix carries forward unchanged** — upstream
  beta.12 still has the `^[0-9a-f]{64}$`-only regex with byte-identical context.
- **Patch 081 is upstream-absorbed** — commit `6ae995c7f` added an identical
  `layoutFontChecksum()`.
- **New requirement:** commit `288a2bd` ("Rules for forks") mandates README and
  About-screen fork attribution (planned patch 090).

## Patches

The `patches/` directory is intentionally empty pending Phase 1 re-targeting.
Patches will be numbered to mirror the beta.11 series (010–081) where the
content carries forward, plus new patches (090-fork-attribution) as needed.

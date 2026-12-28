# Fork build/test workflow — beta12 (historical, kobalt_ru)

> **Historical profile:** this document describes the beta12 series and its
> device baseline. It is not the current implementation/export workflow. For
> current RC1 code, EPUB/FB2 analysis, CI and handoff use
> [AGENTS-rc1.md](AGENTS-rc1.md). Beta 12 patches and `build/source-beta12/`
> must not be used as the RC1 source of truth.

Version-specific instructions for the **historical beta12 series**. Durable agent
rules (branch discipline, uploads, main-thread, UI review, cleanup) stay in
[AGENTS.md](AGENTS.md). Do not duplicate durable rules here.

## Historical series and source export

- Active series: `platforms/beta12/series.json` (patches `010`→`070`), upstream
  pin `288a2bdb…` registered in `upstream.lock.json` as profile `beta12`
  (prepare script `platforms/beta12/prepare_candidate.py`).
- Export the pinned tree from the repository root (Python 3.9+ and Git):
  `python3 scripts/prepare_source.py --version beta12` → ignored
  `build/source-beta12/`. The lock's default profile is still `beta11`, so
  always pass `--version beta12` explicitly for current work. Profiles `beta10`
  (ordered `platforms/patch-series`) and `beta11` remain reproducible historical
  series; never reassign a profile to a different beta.
- Mechanics and patch-ownership rules: [doc/patch-only-build.md](doc/patch-only-build.md).
  Keep edits in the canonical beta12 patches under `platforms/beta12/patches/`
  and refresh their SHA-256 in `series.json`; the exported tree is never the
  source of truth. Do not restore root `src/`, `assets/` or `dependencies/` or
  build from historical root-tree instructions.

## CI lanes and artifacts

| Workflow | Role | Artifact |
|---|---|---|
| `beta12-build.yml` | historical product build (Qt5 device package) | `Kobalt-ru-beta12-candidate-qt5-UNVERIFIED-<sha>` (full installer) and `Kobalt-ru-beta12-reader-library-qt5-<sha>` (small overlay) |
| `beta12.yml` | migration/audit gate (fast, no package) | — |
| `beta12-desktop.yml` | desktop compile and fork tests | — |
| `beta11.yml` | legacy audit lane for the beta11 series | `Kobalt-ru-beta11-*` (legacy) |
| `patch-series.yml` | ordered-series regression lane (beta10 profile) | `Kobalt-ru-beta10-series-qt5` |

- The beta11/patch-series artifacts are **not** proof that the historical beta12
  series was applied; only the beta12 build is. Do not claim a full/all-variant
  run from a focused workflow selection, and run relevant added tests in the
  selection you used.
- Two-artifact handoff rule: when the installed Bootstrap is compatible and
  does not need updating, give the small reader-library overlay
  (`Kobalt-ru-beta12-reader-library-qt5-<sha>`) as the primary download, not
  the full installer, and state which package you linked and why. Use the full
  installer for a required Bootstrap/payload update or an initial install, and
  check whether changed assets or other non-library payload files also require
  it. If installed compatibility is unknown, explain the prerequisite rather
  than assuming the overlay is sufficient.
- Triggers are path filters, not branch rules. A push touching
  `platforms/beta12/patches/**`, `platforms/beta12/series.json`,
  `platforms/beta12/*.py`, `platforms/patch-series/**`, `scripts/**`, `tests/**`,
  a workflow file or `upstream.lock.json` starts the beta12 lanes by itself
  (example: `70e4543` → audit gate, desktop fork tests and qt5 package, all
  green); `doc/**`, `*.md` and `external/**` start nothing, so those commits
  carry `[skip ci]`. Do not dispatch: the agent's token gets HTTP 403, and a
  follow-up code commit is the normal way to get a run.
- Device handoff: give build number, runtime source, artifact and a test
  scenario **by actions** (see `AGENTS.md`, "Handing a build to the device"),
  not a list of changed items;
  physical validation remains separate. Follow the full-profile backup/schema
  contract before installing or rolling back a migrated profile. Do not restore
  an old binary over a migrated profile and call it a safe rollback.

## Local build, checks and tooling

- Kobo **Qt5 / Libra 2** is the priority for this fork; keep shared code
  portable. Desktop and Android are not release blockers. Qt5 uses old Qt 5.2
  APIs: avoid newer overloads such as the two-argument `QScopedValueRollback`
  constructor.
- Read the affected validation guide under `doc/validation/`.
- Device journals: analyze them with `python3 scripts/check-dump.py` first and
  extend that script when a question needs a new section (see `AGENTS.md`,
  "Device journals and the dump checker").
- Local SDK build: `KOBALT_FORK_NAME=kobalt_ru bash platforms/kobo/build.sh qt5`.
  CI builds the package in the SDK container, not from the root `platforms/kobo`.
- `gh run list/view/watch` and check annotations identify results;
  download/log redirects may be inaccessible from Arena. Do not call a failed
  fetch a pass. A manual workflow dispatch or cleanup can return 403; use the
  push-triggered run and report the permission limit instead of requesting
  credentials.
- Qt6 is one-off/manual only. Historical artifacts are archived, not current
  builds. Do not enable it on every push.
- Offline checks: `git diff --check`, the shared EN/RU string and placeholder
  checks (`platforms/strings.cmake`, `platforms/strings-test.cmake`), and
  `bash platforms/ci/test.sh` when its dependencies exist. Report missing tools.
- Native regressions and package validation must both pass before offering a
  checked build.

## Ownership and acceptance docs

- Shared-code ownership: [doc/fork-delta.md](doc/fork-delta.md) plus the active
  series `platforms/beta12/series.json`. Always export pristine pinned upstream
  and apply the complete active series; the retained dirty root source tree is
  not that export.
- **Behaviour of opening and rotation is decided in one place:**
  [doc/reports/beta12-rotation-model.md](doc/reports/beta12-rotation-model.md)
  (invariants A1–A6, schemes for opening and rotation, the rule that a ready
  layout is never recounted, and that page numbers are shown instead of
  percentages). Bring code to that document; if code and document disagree, the
  document wins until the user changes it. Agreed parts move to
  `doc/reader/viewport.md` and `doc/reader/opening.md`.
- Historical device acceptance/evidence: `doc/reports/beta12-fork-verification.md`,
  `doc/reports/beta12-device-test-plan.md` and `doc/reviews/`.
  `doc/validation/` holds reproducible checks. A docs-only commit is not a new
  tested binary.
- Open-time comparison diagnostics (EPUB / large FB2 / regular FB2):
  [doc/reviews/open-time-diagnostics.md](doc/reviews/open-time-diagnostics.md).
- Device dumps of this series: `external/reports/archive/beta12/` (index,
  version note and the list of builds:
  [README](external/reports/archive/beta12/README.md)). New runs add a
  directory there, not on the top level. Reports name the build they came from
  (`doc/reports/beta12-*.md`).
- Next source: `v1.0-RC.1` = `8fe1ec9f…` (869 commits after beta.12). The RC1
  work order and risks are in
  [doc/reports/rc1-migration-plan.md](doc/reports/rc1-migration-plan.md), and
  the current RC1 workflow is [AGENTS-rc1.md](AGENTS-rc1.md). Beta.12 remains
  the historical device baseline until RC1 passes its own acceptance; this
  paragraph does not make beta12 the source for current RC1 implementation.

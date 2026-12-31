# Fork build/test workflow — RC1 (kobalt_ru)

Version-specific instructions for the **current RC1 development profile**.
Durable agent rules (branch discipline, uploads, main-thread checks, UI review
and cleanup) stay in [AGENTS.md](AGENTS.md). Do not duplicate those rules here.

**Source boundary:** all new implementation and EPUB/FB2 conclusions use
upstream `v1.0-RC.1` plus the RC1 patches. Beta 12 is an obsolete source tree
for current implementation and a historical/device baseline only. In
particular, do not use `build/source-beta12/` as the RC1 code base or as
evidence of RC1 EPUB behavior. [AGENTS-beta12.md](AGENTS-beta12.md) is retained
only as the historical beta 12 workflow.

## 1. Current profile and source of truth

- Profile: `rc1` in `upstream.lock.json`; upstream pin
  `8fe1ec9f22a6c43fc76c897f30f24f827e156d05` (`v1.0-RC.1`).
- Canonical series: `platforms/rc1/series.json`; exporter:
  `platforms/rc1/prepare_candidate.py`.
- The lock default is still `beta11`; always pass `--version rc1` explicitly.
  Never reassign a profile to another upstream or use `main`/`latest` as a pin.
- At the time of this workflow, `010-ru-localization`, `020-build-integration`,
  `030-reader-ui`, the FB2 layers `050`–`100` and `110-fb2-kobo-routing` are
  `prepared`; the remaining RC1 layer (`120-comics-epub`) is `planned`.
  `series.json` is authoritative for status and hashes. Older migration notes
  may lag behind it; do not copy their statuses into RC1.
- The export contains only the prepared/ready ordered prefix. Its
  `series-provenance.json` policy is `rc1-partial-series` while planned layers
  remain, and it is **not a candidate**. A prefix apply check is not full-stack
  acceptance.

Patch mechanics and ownership are in
[doc/patch-only-build.md](doc/patch-only-build.md). Code-content principles for
what a fork patch may do to upstream code (minimal hunks against current RC1,
no silent transfer losses, real-text ink measurement, single locale resolution
path, no dead fork symbols, behavior-level tests) are normative in
[doc/patch-principles.md](doc/patch-principles.md); every beta12-era fix ported
to RC1 needs a recorded disposition there (P3). Keep edits in the canonical
RC1 patches under `platforms/rc1/patches/`, regenerate each patch against
“pristine RC1 + preceding RC1 layers”, and refresh its SHA-256 in
`platforms/rc1/series.json`. The exported tree is never the source of truth.
Do not restore root `src/`, `assets/` or `dependencies/`, and do not turn a
beta 12 patch into an RC1 patch without a fresh RC1 apply/context review.

## 2. Export and verification commands

From the repository root (Python 3.9+ and Git):

```bash
# Export pristine RC1 plus the currently prepared RC1 layers.
python3 scripts/prepare_source.py --version rc1

# Offline form; the pinned commit must already be present locally.
python3 scripts/prepare_source.py --offline --version rc1 \
  --output build/source-rc1-offline

# Validate the current RC1 lock/manifest/hashes and apply the prepared prefix.
# This script performs no network access.
python3 platforms/rc1/verify_series.py \
  --report build/rc1-series-report.json
```

The low-level offline entry point is also available as
`python3 platforms/rc1/prepare_candidate.py --output build/source-rc1-direct`;
use the lock-driven wrapper for normal work so the profile and pin are checked
in one place. The exporter refuses to overwrite an existing output directory;
choose a new ignored path when regenerating. Inspect the resulting
`build/source-rc1/series-provenance.json` before drawing any code conclusion.

`platforms/rc1/audit.py` is a **historical migration probe**: it tests the old
`platforms/beta12/series.json` patches independently against pristine RC1. It
does not verify the current RC1 series, and an old `build/rc1-audit/report.json`
is not a green/red verdict for `platforms/rc1/series.json`. Use
`verify_series.py` for the current profile; retain `audit.py` only for migration
analysis.

## 3. RC1 EPUB/FB2 work

- Inspect and implement against the RC1 export, including its current
  `src/publication/`, `src/engine/blaze/` and test layout. The FB2 plan and its
  component inventory are in
  [doc/reports/fb2-implementation-inventory.md](doc/reports/fb2-implementation-inventory.md).
- The FB2 design is a chapter/container model: lazy chapter windows, per-chapter
  document/layout caches, stable chapter names and `DocFragment` indices,
  chapter-aware positions, notes, search and annotations, and preservation of
  UTF-8/supported legacy encodings and binary resources. Do not silently
  substitute the beta 12 whole-book/slice implementation.
- Preserve EPUB and Markdown behavior and run their existing regression tests,
  including page windows, document caches, search, positions and page estimates.
- `rupor-github/fb2cng` at commit
  `ad9a86556af9c9651a75f8c22e03baecf4276db8` is a parsing/test-scenario
  reference only (GPL-3.0). Apply its structural parsing approach to the RC1
  container model; do not copy its converter as a ready RC1 runtime component.
- The mandatory spike is **section 7** of the FB2 implementation inventory. It
  must be completed and recorded in `doc/reports/fb2-rc1-spike.md` before
  production FB2 code or enabling a default flag. The report records native
  diagnostic CI run `52781755135` (job `163372158051`, source `beee8f1d`), but
  its §7 gate is `NOT_PASSED` (`0 PASS / 0 FAIL / 7 BLOCKED`). In §7.7 the
  malformed-XML and duplicate-ID refusal controls pass, while source-generation/
  revocation integration and limit policy remain untested; this is not a full
  §7.7 pass. Static inspection is not a substitute. A failed or unrun spike
  blocks the feature; the old beta 12 slice path is not a hidden fallback.
- Timing figures in the FB2 documents are targets, not RC1 measurements.
  Measure index construction, window opening, turns and cold opening on the
  actual RC1 build and record the method and environment.

## 4. CI lanes and evidence

| Workflow | RC1 role | What it does not prove |
|---|---|---|
| `rc1.yml` | lock/script tests, current-series verifier, prepared-prefix export | native build, package or device acceptance |
| `rc1-desktop.yml` | Linux desktop compilation and selected RC1 fork regressions | a full native suite unless the run explicitly includes it; device behavior |
| `rc1-build.yml` | Kobo Qt5 SDK build, package validation and RC1 installer/overlay artifacts | physical-device validation |
| `rc1-fb2-device-checks.yml` | desktop FB2 tests, scripted raw-FB2 scenario book/catalog (`platforms/rc1/fb2_device_checks.py`) and the Qt5 evaluation handoff ZIP for production layers 050–100 | on-device scenario acceptance until the checks are run on hardware |

The Beta12 workflows (`beta12.yml`, `beta12-desktop.yml`, `beta12-build.yml`)
are manual-dispatch only since 2026-12-31; they no longer run automatically.

The current-series verifier is called by `rc1.yml`; the historical
`platforms/rc1/audit.py` is not. Beta 11/beta 12 artifacts are not evidence that
the RC1 series was applied.

Every functional change, including a fix or optimization, needs a new or
extended automated test in the same patch and a successful corresponding CI
job. A layer must not move to `prepared`, enable a default flag, or be released
on the basis of apply-check alone. Keep the test and its CI registration with
the implementation.

Path filters, not branch names, start Actions. RC1 code/tooling paths and
`upstream.lock.json` trigger the relevant RC1 lanes; documentation and
`external/**` alone do not. Do not dispatch workflows to manufacture evidence;
report an unavailable run or permission instead.

## 5. Local checks, Kobo and device handoff

- Kobo **Qt5 / Libra 2** remains the priority for this fork; keep shared code
  portable and avoid APIs newer than the Qt5 target. Desktop and Android are
  not release blockers. Qt6 is one-off/manual only.
- Build from the exported RC1 tree using its own RC1 `cmake` presets,
  `doc/building.md`, `doc/validation.md` and SDK instructions. The old beta 12
  `platforms/kobo/build.sh` path is not present in the RC1 export; do not use it
  as an RC1 command. CI's SDK-container build is the package reference.
- Offline checks include `git diff --check` and
  `python3 -m unittest discover -s scripts -p 'test_*.py' -v`. In the exported
  RC1 tree, the string/placeholder and source checks are
  `cmake/strings.cmake`, `tests/build/strings-test.cmake`,
  `tools/checks/source-checks.cmake` and `tools/ci/test.sh` when their CMake and
  script dependencies exist. The old beta 12 `platforms/strings*.cmake` and
  `platforms/ci/test.sh` paths are not RC1 commands. Run native tests and package
  validation when their tools are available; explicitly report missing CMake/Qt
  tools and skipped checks.
- For an RC1 device journal, start with
  `python3 scripts/check-dump.py --profile rc1 <journal or unpacked dump>`.
  The RC1 profile reports observed container telemetry, absent fields and
  observed unit indices without treating missing events as a pass; stable IDs
  require comparison across runs. The default checker
  invocation remains the historical beta 12 checklist; do not infer RC1 behavior
  from beta 12 events or from missing RC1 telemetry.
- Device handoff must name the build number, runtime source, artifact and test
  scenarios **by actions**, and must state that physical validation is separate.
  CI upload artifact names are
  `Kobalt-ru-rc1-candidate-qt5-UNVERIFIED-<sha>` and
  `Kobalt-ru-rc1-reader-library-qt5-<sha>`. Inside those artifact folders,
  `platforms/rc1/collect_candidate.py` writes the full installer as
  `Kobalt-ru-rc1-qt5.zip` and the small overlay as
  `Kobalt-ru-rc1-reader-update-qt5.zip`; use the paths printed by the CI handoff
  step rather than treating an upload-artifact name as a ZIP filename. Use the
  overlay only when installed resources/bootstrap compatibility is confirmed;
  otherwise use the full installer. Preserve the full-profile backup/schema
  contract and never call restoring an old binary a safe rollback for a migrated
  profile.

## 6. Acceptance gate

Before offering an RC1 build as accepted, require the relevant native regression
run, the Kobo Qt5 package check and the device scenarios. Record runtime source,
CI run/artifact, scope, measured results and **unrun checks**. A docs-only
commit is not a new tested binary. The FB2 acceptance additionally requires the
section 7 spike, EPUB/Markdown regressions, encoding/notes/search/position
coverage and measured targets; none of these is satisfied by this tooling pass.

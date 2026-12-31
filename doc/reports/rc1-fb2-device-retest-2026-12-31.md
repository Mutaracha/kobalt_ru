# FB2 device retest — 2026-12-31

## Observed on package 880f96e8f

The earlier device run opened `fb2-device-check.fb2` in Kobalt and passed
`check.fb2.open`, but did not complete device acceptance:

- `check.fb2.paging` and `check.fb2.toc` were skipped with
  `step 3: the host cannot open benchmark`. The inherited upstream templates
  contained `open: "benchmark"` in setup (and in the TOC step), despite the
  scenario's `book` field being `fb2check`.
- `check.fb2.notes` failed with `step 1: could not find long note`. The FB2
  converter renders a note reference with its numeric label (`1` in the
  fixture); the source caption `long note` is not present in the generated
  XHTML link.
- The float-footnote panel showed the note title as a separate centred bold
  heading and the `↩` backlink as a separate block at the bottom.

## Changes in this handoff

These changes are **not yet built or device-accepted**. The new patches have
only passed clean apply-chain verification and Python tooling checks so far.

- Layers 100/006 use the FB2 title element as the localized document title for
  the generated notes page, with the existing `link_panel.footnote` fallback.
  Individual note labels remain inline `footnote-label` elements, followed by
  `↩` backlinks in the note text flow. The note id, `epub:type="footnote"`,
  `noteref`, and backlink href are preserved.
- Layer 060 and standalone layer 002 carry the corresponding FB2 index source
  and tests. Canonical/standalone FB2-owned source and test files are
  byte-identical.
- The FB2 device fixture contains a 536×724 grayscale PNG portrait cover,
  extracted and validated as 1,807 bytes. Validation checks chunk CRCs, the
  zlib stream, scanline length, and decodes all PNG row filters. The fixture is
  64,981 bytes and has
  SHA-256 `6dcb383b1a169c44b766aede05df1f473b80928afc698420d07e9a4290d146f1`.
- `platforms/rc1/fb2_device_checks.py` recursively retargets inherited `book`
  and `open` values from `benchmark` to `fb2check`; preparation and package
  inspection reject any remaining benchmark open step. The notes scenario
  holds the actual numeric link label `1`. The pinned benchmark package is
  retained.

Fresh clean-chain comparisons passed: canonical `010` through `110` and
standalone `001` through `006` both reproduce the edited final trees. The
installed 100/006 patch is 10,494 bytes with SHA-256
`f9b03d615d75cac84cd4ee01c10efad90451f5cda64e2ef1193d3557ac124092`;
layer 110 is unchanged. `verify_series.py` reports `apply_chain: passed`,
`native_build: not-run`, and `device_validation: unverified`.

## Previous CI evidence (not evidence for this handoff)

The following runs exercised the earlier 64cc2a76 implementation, not these
new patch files:

- RC1 series verification: `52988771349` — success.
- RC1 desktop fork tests: `52988771354` — success.
- RC1 Qt5 device package: `52988771262` — success.
- RC1 FB2 device checks: `52988771198` — success.
- Pristine RC1 standalone FB2 provider: `52988771211` — success.

The old device-checks artifact is
`Kobalt-ru-rc1-fb2-device-checks-UNVERIFIED-64cc2a7654919f3553695c26846ae67c1674c4e9`
from run `52988771198` (51,985,421 bytes). It is a package handoff, not proof
of physical-device acceptance.

## Current local checks

- 35 `scripts` unit tests passed.
- 15 `platforms/patch-series` unit tests passed.
- Focused FB2 fixture determinism and decoded-cover tests passed.
- All four preparation scenarios target `fb2check`; no inherited benchmark
  open remains, and the benchmark package entry is unchanged.

There is no CMake/Qt/native-test toolchain and no `adb` in this environment.
No new native build, CI run, or physical-device run has occurred.

## Acceptance still required

**UNVERIFIED on hardware.** Build and run CI for this handoff, produce a new
Qt5 device package, and install that package using the existing RC1 handoff
instructions. Open `fb2-device-check.fb2` from the Kobalt library (not
★ Kobalt Benchmark), and run all four `check.fb2.*` scenarios. In particular,
inspect the localized notes-page title and the float-footnote panel for the
inline numeric label and trailing backlink.

Fresh device screenshots and a new validation report for this handoff are
required before marking device acceptance complete. The earlier observations
that `preview_image_height=0` and `decoded_images=0` do not establish the cover
bug's root cause; a new cover screenshot and decoded-image evidence are needed.

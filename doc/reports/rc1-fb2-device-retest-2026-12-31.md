# FB2 device retest — 2026-12-31

## Observed on package 880f96e8f

The previous device run opened `fb2-device-check.fb2` in Kobalt and passed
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
  heading and the `↩` backlink as a separate block at the bottom. The generated
  note body had the title and backlink inside the typed `aside` as block
  elements.

## Fix in 64cc2a76

- Canonical layer 100 and standalone layer 006 now render the note title as a
  plain inline `footnote-label` at the start of the first note paragraph and
  put generated backlinks in the last note paragraph's text flow. The note id,
  `epub:type="footnote"`, `noteref`, and backlink href are preserved. The
  package test checks the resulting markup and the existing note-link/backlink
  navigation test remains in place.
- `platforms/rc1/fb2_device_checks.py` recursively retargets inherited `book`
  and `open` values from `benchmark` to `fb2check`; preparation and package
  inspection reject any remaining benchmark open step. The notes scenario
  holds the actual numeric link label `1`.
- The standalone and canonical FB2-owned files are byte-identical. Fresh
  apply-chain checks passed (`CHAIN110_PLAIN_LABEL_IDENTICAL` and
  `CHAIN006_PLAIN_LABEL_IDENTICAL`). The 100/006 patch is 6528 bytes with
  sha256 `89eec7d020bce724944c827ae28b5fbce96e2aa67b50cf407039ac5a619338ba`;
  layer 110 is unchanged.

## CI evidence on 64cc2a76

- RC1 series verification: `52988771349` — success.
- RC1 desktop fork tests: `52988771354` — success.
- RC1 Qt5 device package: `52988771262` — success.
- RC1 FB2 device checks: `52988771198` — success.
- Pristine RC1 standalone FB2 provider: `52988771211` — success.

The device-checks artifact is
`Kobalt-ru-rc1-fb2-device-checks-UNVERIFIED-64cc2a7654919f3553695c26846ae67c1674c4e9`
from run `52988771198` (51,985,421 bytes). It is a package handoff, not proof
of physical-device acceptance.

## Acceptance still required

**UNVERIFIED on hardware.** Install the new artifact using the existing RC1
handoff instructions, open `fb2-device-check.fb2` from the Kobalt library (not
★ Kobalt Benchmark), and run all four `check.fb2.*` scenarios. In particular,
inspect the float-footnote panel for the inline label and trailing backlink.
A screenshot and the new validation report are required before marking the
device acceptance complete.

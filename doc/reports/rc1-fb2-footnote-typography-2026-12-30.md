# RC1 FB2 footnote typography — 2026-12-30

## Evidence and scope

The supplied `fb2 screen_006.png`, `fb2 screen_008.png`, `epub screen_001.png`
and `epub screen_004.png` show the same remaining differences: the converted
FB2 note is larger than the EPUB reference and contains a trailing `↩` both in
the link panel and in the bottom note. The earlier `check.fb2.notes` result
only proved that the preview opened; it did not establish typography or
arrow absence.

This change is limited to the synthetic EPUB produced by the FB2 converter.
Publisher EPUB and source-authored links are not rewritten. The generated
return backlink is removed; forward navigation to the note and the source
notes title/localization remain intact.

## Implementation

- Canonical layer `100-fb2-float-footnotes` and standalone layer
  `006-fb2-float-footnotes` are identical regenerated patches.
- Generated notes use `<aside class="section fb2-note" epub:type="footnote">`.
  The FB2-only class scopes the converter CSS and does not change ordinary
  publisher EPUB styling.
- In-page FB2 notes use `0.64rem` text and `0.512rem` labels, with superscript,
  normal label weight/style and the accepted `0.5em` label margin. The rules
  are restricted to `inside-inpage-footnote`.
- `renderNotes()` no longer emits `link-backlink` or `&#8617;` (`↩`). This also
  prevents the popup serializer, which strips anchors but retains their text,
  from showing the arrow.

The installed patch is 16,674 bytes with SHA-256
`919f5a7cefb201d0e525ad0f50f04a67d758caf02dcac275908259af2f16e903`.
`series.json` and `migration.json` carry the same pin.

## Regression coverage

`tests/unit/engine/fb2_provider.cpp` now checks:

- generated notes contain neither `link-backlink` nor the back-arrow;
- the typed `fb2-note` aside and inline label survive conversion;
- the generated stylesheet contains the FB2-only size and superscript rules;
- the popup does not contain `↩`;
- after following the note reference with `inpage_footnotes` enabled, computed
  text and label sizes resolve to the accepted `0.64rem`/`0.512rem` range and
  the label is a normal-weight superscript.

The first native CI run exposed that the new test had opened with the default
disabled footnote setting, so its scoped rules were intentionally skipped. The
regression now enables `inpage_footnotes`, matching the device scenario. With
linked page notes, `showSpineItems()` also reopens the whole book without
entering the requested chapter; the test now explicitly uses `goTo()` with the
captured chapter position before inspecting the popup. These are test-setup
corrections, not claims of visual acceptance.

The final clean patch passed native CI for commit
`45147de0d40fb310a9e5ff8587454c20d54e7cd3`:

- series verification: run `53012604803`;
- standalone FB2 provider: run `53012604738`;
- desktop fork tests: run `53012604822`;
- Qt5 device package: run `53012604729`;
- production FB2 device checks/package: run `53012604868`.

The device installation text now requires fresh screenshots of both the
bottom note and popup at the same `font_pixels` as the EPUB reference. A
completed scenario or an ARM package alone is not visual acceptance.

## Local validation completed

- `python3 platforms/rc1/verify_series.py --report build/rc1-series-report.json`:
  all ten prepared layers applied; `apply_chain: passed`.
- `python3 -m unittest discover -s scripts`: 35 tests passed.
- `python3 -m unittest discover -s platforms/patch-series`: 15 tests passed.
- Fresh offline RC1 export `/tmp/rc1-footnote-export4` contained the new
  converter and test source; canonical and standalone final FB2 files compared
  byte-identical, and the exported files matched the inspected final sources.
- Device input preparation retained the 64,981-byte fixture with SHA-256
  `6dcb383b1a169c44b766aede05df1f473b80928afc698420d07e9a4290d146f1`, the
  benchmark EPUB, and all four FB2 scenarios.
- `py_compile`, JSON parsing and `git diff --check` for the changed patch and
  metadata files passed.

## Still required

The final native and package CI runs above passed, but no `adb` or fresh
hardware run was available in this sandbox. No new device screenshots or
hardware validation report are claimed. The previous `a9d1abe7` hardware
evidence remains historical and does not establish acceptance of this fix.
Fresh bottom-note and popup screenshots at the reference `font_pixels`, plus
a new hardware validation report, are required before marking visual
acceptance complete.

# RC2 native-FB2 candidate: validation and RC1 disposition

**Assessment date:** 2026-12-30

**Candidate source:** upstream `develop@edee35ea0a8f05c58142e8e13504a76998857685`

**Target:** Kobo firmware 4 / Qt5 evaluation package

**Status:** CI candidate validated within the stated scope; physical-device validation **UNVERIFIED**

## 1. Scope and verdict

This is a pristine-upstream native-FB2 **candidate**, not an official Kobalt RC2
release or tag. The SDK is kobuild `1.0.0-rc.2` at
`e50c8853ff601d84a32d40fa75f553b0829612f2`; that SDK version is not an official
Kobalt application release either.

No RC1 source layer is an input to this candidate. The workflow checks out the
exact upstream commit and adds only a deterministic raw-FB2 fixture and its
evaluation scenario catalog. It explicitly checks that RC1-only
`src/publication/fb2_epub.cpp` and `src/publication/fb2_unit_index.cpp` are
absent.

“Native” here describes the upstream source/provider/engine path. It does not
mean that every large book is parsed as one raw DOM: upstream documentation
says that small FictionBooks use the validated stream, while larger ones are
converted to XHTML chapters, decoded images and a chapter/document cache.

## 2. Validation evidence

| Check | Result | Boundary |
|---|---|---|
| Exact source and overlay | Passed in CI | The only tracked overlay is `tools/eval/scenarios.json`; the only new file is `tests/fixtures/fb2-device-check.fb2`. |
| Upstream native tests | Passed in run `53150957021`, job `164589786007` | The selected CTest cases were `model.local-resources` and `engine.document-cache`. This was not the full native suite or an all-variant release gate. |
| Kobo Qt5 evaluation build | Passed | The workflow built `build/kobo-qt5-eval/Kobalt-nickel-qt5-eval.zip` with the pinned kobuild SDK. |
| Package inspection/handoff | Passed in CI | `fb2_device_checks.py collect` inspected the ZIP before upload: source identity, test-only overlay marker, packaged raw FB2 bytes, fixture digest, required evaluation files and the four `check.fb2.*` scenarios. |
| Uploaded package | Artifact `rc2-native-fb2-qt5-53150957021`, ID `18406694133`, 51,374,543 bytes | The artifact is for investigation, not device acceptance. |
| Independent local artifact download | Failed | GitHub redirected to an Azure blob URL and the sandbox connection ended with `EOF`. I did not inspect the downloaded ZIP locally and do not claim an independently verified artifact hash. |
| Physical Kobo test | **UNVERIFIED** | No physical device was attached or tested. CI and package inspection do not establish reader behavior on firmware 4. |

The successful run followed commit `3ecc798e5f2a3e63518912f3ec13dcf56896e240`.
The preceding run failed because the workflow built the two small test targets
but not the `kobalt-desktop-tests` executable required by
`cmake/desktop/run-test.cmake`; commit `3ecc798e` added that target. The new run
passed both selected tests and skipped the failure-report step.

The deterministic FB2 fixture used by the helper is 104,836 bytes with SHA-256
`f7650fd6788fe29715b42f92daa354071a00e9e6c883f0d09ce1323d8d549503`. The device
scenarios are `check.fb2.open`, `check.fb2.paging`, `check.fb2.toc` and
`check.fb2.notes`. These are test inputs, not evidence that a device passed them.

## 3. RC1 patch-by-patch disposition

There are two different questions:

1. **What belongs in the pristine upstream candidate?** No RC1 patch belongs in
   it; the candidate is built from upstream `edee35ea` plus test data only.
2. **What happens to the RC1 fork series?** The existing RC1 series remains
   unchanged. The table below says whether each layer is independent, superseded
   by the upstream native design, or still needs a behavioral decision.

| RC1 layer | Disposition for the native candidate / RC1 series |
|---|---|
| `010-ru-localization` | **Independent fork layer; do not apply to the pristine candidate.** Keep it in RC1 if the RU product requires it, and rebase/review it against the chosen upstream base separately. It is not needed for the native FB2 parser. |
| `020-build-integration` | **Independent build/product layer; do not apply wholesale.** The candidate uses upstream build files and the pinned SDK. Retain fork-specific RU assets, packaging and update-policy changes only in the RC1 profile; review any future Kobo-specific build change separately. |
| `030-reader-ui` | **Independent UI layer; do not apply to the pristine candidate.** Keep it in RC1 for fork UI/product reasons. Native FB2 tests and package construction do not validate its visual behavior; UI/device acceptance remains separate. |
| `050-fb2-epub-provider` | **Superseded for the native candidate.** Do not add RC1 `fb2_epub.*` or register FB2 through `Input::Epub`. Upstream already has the `FictionBook` provider, `FictionChapters`, `ResourceCache::Format::FictionBook`, `doc_format_fb2` and the FB2 stylesheet. Keep the RC1 synthetic-EPUB chain only if that separate profile is intentionally maintained. |
| `060-fb2-unit-index` | **Do not port as a unit.** Upstream has streaming source validation, ZIP member selection/CRC checking, chapter conversion and chapter caching. Its temporary decoded-image/chapter-cache model is not proven to have RC1’s lazy byte-range `UnitIndex` semantics; if lazy source-range binary access is a requirement, test that difference explicitly. |
| `070-fb2-indexed-provider` | **Superseded by the upstream native endpoint/chapter path.** Do not replay RC1’s indexed-provider implementation or its old Qt5 compatibility edits blindly. The upstream Qt5 package build passed, but this does not prove every FB2 runtime path on a Qt5 device. |
| `080-fb2-robustness` | **Behavioral decision required; do not apply as a unit.** Upstream rejects DTD and entity-reference tokens and has a test expecting DOCTYPE FB2 to be unreadable, whereas RC1 intentionally recovers from bare DOCTYPE/named entities. RC1 also specifies first-wins handling for inner duplicate IDs, while upstream uses `QHash::insert` for chapter anchors (last insertion wins). Malformed-paragraph recovery, dangling-link handling, binary inclusion and metadata fallbacks need native tests before any selective port. |
| `090-fb2-structure` | **Partly superseded, with a concrete Russian-FB2 gap.** Upstream has native section/heading handling and long-section splitting. However, its converter recognizes `body name="notes"` and `body name="comments"` only; RC1 also recognizes localized note-body names and classifies late non-note bodies. If Russian FB2 files use names such as `примечания`, a narrow native implementation and regression test are required; do not copy the whole RC1 structure layer. |
| `100-fb2-float-footnotes` | **Replace the markup mechanism, but do not assume visual parity.** Upstream emits `role="doc-footnote"` and has generic in-page footnote support. RC1’s `fb2-note`/`footnote-label` markup, `0.64rem`/`0.512rem` typography and no-back-arrow assertions are not established by the two selected CI tests. Keep the RC1 layer for its synthetic chain; for the native candidate, compare note navigation and computed typography and port only a demonstrated requirement. |
| `110-fb2-kobo-routing` | **Partly superseded; a narrow fallback may remain.** Upstream handles the exact MIME values `application/x-kobo-fb2` and `application/x-fictionbook+xml` through its direct `Document` route. RC1 additionally rescues other nonempty MIME values by the FB2 suffix and contains an archive-inspection fallback. Upstream `BookProviders::resolve` uses the suffix only when the media type is empty, and its direct document route does not need RC1’s ZIP-inspection fallback. If `application/fb2` or `application/octet-stream` fallback is required, make a narrow FB2-only routing change with PDF/EPUB precedence tests; do not copy generic local-document routing. |
| `120-comics-epub` | **Planned and unrelated to this FB2 candidate.** The current series has no patch path for it. It remains outside the prepared prefix and outside this assessment’s native-FB2 implementation. |
| `standalone/001`–`006` | **Historical equivalents of prepared `050`–`100`.** Never apply both the standalone chain and the corresponding canonical layers. Their disposition is the same as the table rows above. |
| `native-fb2-review.patch` | **Review-only and not in the series.** Upstream already contains the compound `.fb2.zip` title/suffix helpers and Kobo FB2 MIME handling. Do not apply this old review patch to the pristine candidate; retain it only for RC1 review. |

There is no current `040` patch in `platforms/rc1/series.json`; older documents
that describe the former numbering are historical and must not be used as a
new patch to apply.

## 4. Required follow-up before acceptance

1. Decide whether the native candidate must preserve RC1’s recovery behavior
   for DOCTYPE/entities and duplicate IDs, its localized note-body names,
   late non-note body classification, exact footnote typography, and fallback
   Kobo MIME values. These are product/behavior decisions, not reasons to
   replay old patches unchanged.
2. If any of those behaviors is required, create a new native-FB2 patch on top
   of upstream `edee35ea`, with focused upstream-style regression tests. Do
   not alter the pristine candidate retroactively and do not hand-insert the
   old RC1 layers into the upstream source.
3. Run the affected native tests, rebuild the Kobo Qt5 evaluation package, and
   then run the four FB2 scenarios on a physical firmware-4 device. Save the
   device journals and screenshots; until then, device status remains
   **UNVERIFIED**.
4. Download artifact `18406694133` from an environment with access to GitHub’s
   artifact blob storage if an independent local ZIP inspection is wanted.
   The CI-side inspection succeeded, but the sandbox could not retrieve the
   artifact bytes.

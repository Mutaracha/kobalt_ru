# beta12 fork verification report

**Date:** 2026-12-15 · **Checkout:** `arena/567d6bc0-kobalt-ru` @ `8419a4ce`
**Scope:** code verification of the retargeted beta12 patch series against the
tested beta11 fork baseline (documentation pass first, then patch checks, per
task sequence). Upstream beta12 `288a2bdb7bb4019a6ee005e9c461b4933c4aa8cc`,
series `platforms/beta12/series.json` (7 patches 010→070, `ready`; the
diagnostics-only patch 080 and the search-wait patch 090 were appended later and
are not part of that verification).

Per `AGENTS.md`, each finding separates **observation**, **confirmed
mechanism**, **hypothesis** and **proposed remedy**. Remedies are proposals
only — no patch was modified by this verification.

## 1. Scope and method

- SHA-256 verification of all patch files (7 beta12 + 9 beta11) against their
  `series.json` — 16/16 OK.
- Four trees exported with `platforms/patch-series/apply.py` into
  `build/review/`: `pristine-beta11`, `pristine-beta12`, `beta11-tested`
  (ready-only beta11 series), `beta12-full`.
- Line-parity diff of fork-touched files (`build/review/line-parity.json`,
  33 files with missing lines) plus `path-map.json` (547 upstream renames) to
  separate upstream renames/moves/file-splits from lost fork code. All 33
  files triaged; residuals 0.
- Direct patch-hunk inspection (010–070) and `git show` of the retarget
  commits (`08a75ded`, `76816ef8`, `f995eb9`, `6e242c9`, `71516ea`, `8419a4c`).
- CI evidence via `gh run list`; device evidence from `external/reports/`.
- Offline checks: `git diff --check`, scripts unit tests, patch-series runtime
  parity.

**Not run:** no local build/test — `cmake`, `qmake`, `docker` are absent in
this environment (AGENTS:103-105 "report missing tools"). Native/Qt5 CI
remains the build authority (AGENTS:65); local static analysis cannot replace
it.

## 2. Baseline evidence

| Item | Result |
|---|---|
| CI `8419a4c` | green — 49412354817 (beta12-build, qt5) + 49412354796 (beta12 audit gate) |
| CI `71516ea` | green |
| beta12 CI scope | beta12-build.yml: qt5 only, `ctest -R "^pewter[.]qt5-refresh$"`, artifacts marked UNVERIFIED; beta12.yml: audit gate (lock/series/fork_source only). No beta12 desktop lane, no updater-safety (beta11 has both) |
| Strings | en 2123 / ru 2123 keys |
| Offline checks | scripts unittest 6 OK; patch-series 15 OK + `PASS: 1552 runtime files identical` |
| Line-parity triage | 33 files classified; every missing line is either an upstream rename/move/formatting (§5) or a real loss (§3) |
| Device | `8419a4c` launches on device (user-stated; **not** device-accepted). Crash chain `6e242c9` → `71516ea` (revert comics sync) → `8419a4c` (revert toolbar buttons + return title) |

## 3. Open findings

### D1 — `statusToggle` declared but never initialized or assigned

**Observation.** `src/app/reader/views/navigation.h:290` declares
`QAbstractButton *statusToggle;` with no initializer. `ToolbarComposition`
(`navigation.h:50-64`) has no `statusToggle` member at all. The Navigation
constructor init list (`navigation.cpp:580-596`) ends at `sync(controls.sync)`
— no `statusToggle(controls.statusToggle)`. Nothing in `beta12-full` assigns
the member (grep: decl + two read sites only). Reads: `navigation.cpp:972-977`
(`if (statusToggle) { setGeometry / setVisible / raise }`) and
`navigation_zen.cpp:423-424` (`if (statusToggle) statusToggle->hide();`).

**Confirmed mechanism.** The member is read while its value is indeterminate —
undefined behavior, guarded only by a null-check that itself reads the
uninitialized pointer. beta11 wired it in three places: `ToolbarComposition`
member `statusToggle = nullptr` (beta11 030 patch :1419), constructor init
`statusToggle(controls.statusToggle)` (:927), and assignment
`toolbarComposition.statusToggle = menuStatusButton`
(`reader_build.cpp:855`, 030 :2122). All three are absent from the beta12
retarget (030 usage hunks :1127-1132/:1159/:1175-1176 survived; wiring did
not).

**Hypothesis.** On a fresh heap the read most likely yields null → the status
toggle is silently absent (no crash). Non-zero garbage would call
`setGeometry`/`setVisible` on an invalid `QWidget*`, which matches the
observed stacks in `external/reports/archive/beta12/6e242c9` (`QWidget::setGeometry`,
`QWidget::setAttribute` from `kobalt.so`) — but that member is present in both
the crashing build and the launching `8419a4c`/`f995eb9`, so it is **not**
the differentiator of the crash; treat the crash attribution as unconfirmed
(§6). Practical expectation: silent feature absence, latent UB.

**Proposed remedy.** Restore the beta11 three-piece wiring (with D2), or drop
the member and its reads if the status toggle is intentionally retired — the
latter is a product decision, not a code decision.

### D2 — `menuStatusButton` never created

**Observation.** `reader_p.h:553` declares
`MenuStatusButton *menuStatusButton = nullptr;`; `reader_build.cpp` has zero
creation sites. Consumers null-guard (`reader_refresh.cpp:981-990` inside
`updateMenuStatus`). `readingMenuStatusToggle` is registered in
`tests/integration/lifecycle/tests.cmake:88` with no test body (D10).

**Confirmed mechanism.** beta11 creates the button at
`reader_build.cpp:851-856` (`new MenuStatusButton(topControls)`, objectName
`rrMenuStatusToggle`, `toolbarComposition.statusToggle = menuStatusButton`,
click connection); the beta11 030 patch carries :2118-2123. The beta12 030
retarget lacks these hunks, so the widget never exists and D1's member has
nothing to point at.

**Hypothesis.** The reading-menu status/page-mode toggle is unavailable in
beta12; all touch points no-op through the null guard, so no crash.

**Proposed remedy.** Port the beta11 030 `:2118-2123` creation block plus the
reader_build wiring into beta12 030 — this fixes D1 and D2 together.

### D3 — `darkTheme` / `comics` toolbar buttons never created

**Observation.** `beta12-full` reader_build has no
`toolbarComposition.darkTheme =` / `toolbarComposition.comics =` creation
(grep: zero). The members exist (`navigation.h:63` in ToolbarComposition,
`:291` in Navigation, both `= nullptr`) but the constructor does not copy them
from controls — beta11's line
`sync(controls.sync), darkTheme(controls.darkTheme), comics(controls.comics)`
is missing (line-parity). `Reader::styleForkToolbarActions`
(`fork_reader_actions.cpp:12-22`) dereferences
`toolbarComposition.darkTheme->setCheckable(...)` unguarded but has **zero
callers** in beta12 (beta11 calls it at `reader_build.cpp:942`).
`refreshForkToolbarActions` (`fork_reader_actions.cpp:24-43`, called from
`reader_refresh.cpp:743`) null-guards both buttons. `toggleComicsMode`
(`fork_reader_actions.cpp:45-66`) has zero callers.
`Navigation::styleForkToolbarActions` (`fork_navigation.cpp:52-56`) *is*
called (`navigation.cpp:616`) and is safe — `forkui::styleToolbarAction`
null-guards (`fork_navigation.cpp:27-29`).

**Confirmed mechanism.** `8419a4c` reverted the button-creation hunks as part
of the crash-fix chain; fallout: toolbar dark-mode and comics-mode shortcuts
are gone. Related lines lost with them: the comics-preview exclusion
`!= "rrDarkTheme" / != "rrComicsToggle"` (beta11 reader_build :1001-1002;
beta12 keeps only the `readingMenuKosyncManual` exclusion at :1113) and the
uncalled/dead `styleForkToolbarActions` / `toggleComicsMode`. The features
themselves remain reachable: settings-panel comics mutate exists at
`reader_build.cpp:1632-1635` (`appearanceEdit.mutate(... comicsModeKey ...)`)
and dark mode is in settings.

**Hypothesis.** Lost toolbar shortcuts only — no functional loss of the
underlying features. The original `6e242c9` crash suspect is the reverted
addition set (buttons/return title/comics sync), not the revert itself.

**Proposed remedy.** If the shortcuts are wanted: port the beta11 creation
hunks (reader_build :934/:938, 030 :2150/:2154/:2168), add the constructor
copy `darkTheme(controls.darkTheme), comics(controls.comics)`, and root-cause
the `6e242c9` crash before re-adding (§6). Keep `refreshForkToolbarActions`
null-guards.

### D4 — update guard weakened: 4 guards → 1

**Observation.** beta11 `platforms/kobo/update/download.cpp` carries four
`#ifdef KOBALT_FORK_DISABLE_UPSTREAM_UPDATES` guards: `hasUpdateApi()` :16
(`return false;`), `Download::get()` :57 (Q_UNUSED + disabled error),
`check()` :156 (disabled error), `fetch()` :280 (disabled error). beta12
`src/hosts/kobo/update/download.cpp` keeps **only** `fetch()` :263;
`hasUpdateApi()` :14-17 returns `sizeof(KOBALT_UPDATE_API_URL) > 1`
unconditionally, `get()` :53 enters the redirect loop directly, `check()` :141
returns `"Kobo update verification is not configured"` when `channelApi` is
empty instead of the fork message. `transaction.cpp:488-493` refuses
`Check`/`Update` before any network (present in both trees). The production
define survives (`update/CMakeLists.txt:38`; URL define `:30`, PRIVATE).

**Confirmed mechanism.** With an OTA URL configured, beta12 `hasUpdateApi()`
returns true where beta11 returned false under the fork flag →
`reader_update.cpp:19` proceeds → update UI entry visible; `check()`/`get()`
are reachable without the guard, but the normal flow is still blocked
upstream by `transact()` (Check/Update → `Failed`, before `client.check`) and
downstream by the `fetch()` guard → **no network leak through the standard
update flow**. The `fork_update_guard` test contract is nonetheless broken:
`hasUpdateApi()==false` would fail (exit 1) and `check()` would return
"not configured" rather than "Upstream updates are disabled in kobalt_ru"
(exit 4) — but the test never runs in beta12 CI (D8).

**Hypothesis.** User-visible difference vs beta11: the update UI may appear
(where beta11 hid it entirely) and report a disabled/not-configured error on
check. Direct `Download::check`/`get` calls (in-tree: tests only) would
bypass the guard.

**Proposed remedy.** Restore the three missing guards into the beta12 patch
that owns `download.cpp` (**060-build-integration**) so all four beta11 guards
match; keep the `transact()` guard. Re-run the fork_update_guard test once a
desktop lane exists (D8).

### D5 — return title: size measurement and paint disagree

**Observation.** `ReturnTitle::sizeHint()` (`reader_build.cpp:111`) routes
through `ui::returnTitleSizeHint(*this)` — run-split measurement
(`return_title_text.h:32-44`: serif brand run, RU ×0.90, wordmark split at
"Kobalt"). `paintEvent` (`reader_build.cpp:115-135`) draws the plain caption
with `ui::drawOpticalText(...)` — no run split, no brand face. The
`wordmark_pixels` property read at `return_title_text.h:17-18` has **no
production setter** in beta12 (grep: the two reads only) → falls back to
`label.font().pixelSize()` (already locale-scaled) → wrong pixel basis.
`ui::paintReturnTitle` has zero `.cpp` callers in `beta12-full`. beta11 pairs
the same sizeHint with a production setter
(`reader_build.cpp:877` `returnTitle->setProperty("wordmark_pixels", int(metrics::chrome::titleText))`)
and the paint call (`reader_build.cpp:126` `ui::paintReturnTitle(painter, bounds, *this)`).

**Confirmed mechanism.** Measurement (runs, brand font, nominal design size)
and painting (single run, scaled font, no brand split) disagree in both
content and metrics; the missing setter makes the measured pixels come from
the scaled font instead of the nominal title size (double-scale risk). The
beta12 030 patch contains `paintReturnTitle` usage at patch :3135 with no
caller, and the setter only in a test hunk (:4012); beta11's 030 has the
production pair at :2137/:2110.

**Hypothesis.** Visible on the book-open toolbar: caption width/ink mismatch
(clip or off-center text) and the "Kobalt" brand not rendered in its serif
wordmark face. Visual-only; part of the `8419a4c` revert surface.

**Proposed remedy.** Make the pair consistent: either restore beta11's
setter + `paintReturnTitle` call (brand rendering, correct metrics), or — if
plain painting is the intent — measure with plain text instead of
`returnTitleSizeHint`. Verify on device either way.

### D6 — `displayName` call sites lost (5 of 6)

**Observation.** beta12 has exactly one production call:
`src/app/reader/controllers/text_presets_controller.cpp:278`
(`view.name = textpresets::displayName(preset)`). beta11 has six in
`reader_text_presets.cpp`: :171 (list row), :268 (choice label), :392 (editor
prefill), :548 (header title), :584 (delete-prompt `.arg(...)`), :820 (chosen
label). The helper itself (`src/reading/fork_text_preset_names.h`) is
byte-identical in both trees; the beta12 030 patch keeps the *test* hunks
referencing `displayName` (patch :3563-3675).

**Confirmed mechanism.** The retarget ported the helper and tests but only
one of six UI call sites → renamed and RU-localized preset names fall back to
raw ids in five places.

**Hypothesis.** User-visible in RU: preset list, preset dropdown, rename
editor, reading-menu header and the delete confirmation show raw preset ids
instead of localized/custom names.

**Proposed remedy.** Port the five beta11 hunks (030 :2549/:2558/:2577/:2586/:2595)
into the beta12 files that absorbed them (`controllers/text_presets_controller.cpp`,
`settings/text_presets_panel.cpp`).

### D7 — native_lifecycle standby-reason vocabulary changed

**Observation.** beta12 restructures `canSuspend()` into `standbyBlocker()` +
`canSuspend(bool nickelAllows)` — this structure is **upstream**
(pristine-beta12 has it at :537/:579). The fork's `recordSuspendDecision`
hook survives (`native_lifecycle.cpp:610/:636`) but records upstream's
blocker names. The beta11 fork vocabulary is gone:
`engine-busy`→`engine`, `opening`/`draining`/`opening-drain`→
`book-opening`/`storage-drain`, `sleep-view-check`→`sleep-view`,
`powering-off`→`shutdown`, `reader-pending`→the `sleepWorkBlocker()` reason,
`no-lifecycle`→folded into `idle` (null reason → `"idle"` at :642). New
upstream reasons appear: `nickel`, `recent-touch`, `scenario`,
`sleep-snapshot`.

**Confirmed mechanism.** The standby gate logic itself is preserved (same
conditions, upstream's reorganization) — only the diagnostic/telemetry
reason strings differ from the fork's beta11 logs and docs.

**Hypothesis.** No standby behavior change; log/doc correlation keyed to the
old strings (e.g. the plan's "engine-busy/false" wording) will miss.

**Proposed remedy.** Documentation-level: adopt the upstream vocabulary as
canonical in fork docs/telemetry references, or map old→new in analysis
tooling. No behavior fix required.

**Resolved (21.12.2026).** Canon published in
[automatic-standby.md](../validation/automatic-standby.md#reason-vocabulary-beta12-is-canonical)
with the old→new table; the validation doc now uses `engine`/`idle` instead of
`engine-busy`. Nothing in the code changed.

### D8 — CI coverage gap: fork tests never configured in beta12

**Observation.** beta12 CI = beta12-build.yml (qt5, `pewter.qt5-refresh`
only, UNVERIFIED artifacts) + beta12.yml (audit gate). `tests/CMakeLists.txt`
is included only from `cmake/targets/desktop.cmake:233`; the qt5/qt6 presets
set `KOBALT_TARGET kobo` → the fork unit tests (incl. `fork_update_guard`)
are never configured. `cmake/platforms/regressions.cmake:131-139` has a
`fork_update_guard` branch that compiles `download.cpp`, `transaction.cpp`,
`manifest.cpp`, `stage.cpp`, `zip_resource.cpp` with **only**
`KOBALT_FORK_DISABLE_UPSTREAM_UPDATES` — missing `KOBALT_UPDATE_API_URL`
(defined solely at `update/CMakeLists.txt:30`, PRIVATE) →
`sizeof(KOBALT_UPDATE_API_URL)` at `download.cpp:17` is a compile error — and
links hardcoded `Qt6::Core Qt6::Network` (Qt6 hardcodes elsewhere in the
file) → would break qt5. It also carries `fork_update_guard` registration at
:288. Fork-named tests in the tree: `hosts/kobo/fork_update_guard`,
`ui/fork_presentation`, `ui/reader_controls`.

**Confirmed mechanism.** With no desktop lane, the broken branch is never
configured → its compile error is latent and CI stays green without ever
exercising the fork's update-guard contract (D4) or the lifecycle suite
(D10).

**Hypothesis.** Regressions confined to fork-only code can merge green; beta12's
green CI proves qt5 compile + audit only, nothing about fork behavior.

**Proposed remedy.** Add a beta12 desktop/compile-candidate lane mirroring
beta11.yml (audit + compile-candidate on linux/qt5); before enabling it, fix
the `fork_update_guard` branch (add `KOBALT_UPDATE_API_URL`, replace Qt6
hardcodes with the qt5/qt6 target-aware linkage).

### D9 — `restoreForkToolbarActions` defined but never called

**Observation.** Defined `fork_navigation.cpp:58-62`, declared
`navigation.h:253`, zero callers in `beta12-full`. beta11 calls it at
`navigation.cpp:1012` inside the toolbar-restore path, next to
`forkui::restoreToolbarAction(annotate/search/sync/...)`. The body restores
only `darkTheme`/`comics` (beta11 restored five buttons).

**Confirmed mechanism.** The retarget lost the call site → today dead code
(members are nullptr anyway). If D3 is fixed, the restored buttons' saved
Look/paint mode would never be put back on teardown.

**Hypothesis.** Harmless now; a latent styling leak after a D3 fix.

**Proposed remedy.** Port beta11's call site into the beta12 restore path as
part of the D3 fix, keeping the body in sync with whichever buttons return.

### D10 — five lifecycle tests registered without bodies

**Observation.** `tests/integration/lifecycle/tests.cmake` registers
`fb2ComicsPreviewRoundTrip`, `publisherCapabilitiesAcrossFormats`,
`russianSearchScopeCopy`, `fb2NotePopupRoundTrip` (:71) and
`readingMenuStatusToggle` (:88). None of the five has a `TEST_CASE` in any
lifecycle source (`grep` over `tests/integration/lifecycle/*.cpp` → zero).
beta11 bodies exist in `tests/reader_lifecycle.cpp`:
`publisherCapabilitiesAcrossFormats` :1246/:1256,
`fb2ComicsPreviewRoundTrip` :1314/:1323, `russianSearchScopeCopy` :4080,
`fb2NotePopupRoundTrip` :4119/:4130, `readingMenuStatusToggle` :7975/:7983.

**Confirmed mechanism.** Registration without a body fails at test lookup —
the five would FAIL if the lifecycle suite ran. It never runs in beta12 CI
(D8), so CI stays green over registered-but-failing tests. Related: the
`readingMenuStatusToggle` test covers the D2 feature (button absent anyway).

**Hypothesis.** Enabling a desktop lane surfaces these five failures
immediately (plus D4's `fork_update_guard` compile error).

**Proposed remedy.** Port the five beta11 bodies into the beta12 lifecycle
suite (the suite was split into `annotations/appearance/.../status.cpp` etc.;
choose files by topic), or deregister until ported — prefer porting, they
assert fork features.

### D11 — `annotationActionsSection` lost (dead string)

**Observation.** beta11 030 adds, under `if (styleChanged)`,
`section("annotationStyleSection", ...)` **and**
`section("annotationActionsSection", "annotations.actions_section", true)`
(`reader_annotations.cpp:396-413`). beta12 keeps only the style section
(`reader_annotations.cpp:367-368`, patch :1764). The strings exist —
`assets/en.strings:2445` "Actions", `assets/ru.strings:1922` "Действия" —
with zero references in beta12 src. The integration test
(`tests/integration/desktop/annotation_notes.cpp:555-557`) asserts *absence*
of all three section widgets in the default (style-unchanged) state, so it
passes either way.

**Confirmed mechanism.** When the annotation style **is** changed, beta11
shows "Style" + "Actions" sub-headers; beta12 shows only "Style". The
"Actions" header string is dead in beta12.

**Hypothesis.** Cosmetic menu-structure regression, visible only after
changing an annotation style.

**Proposed remedy.** Port the actions-section hunk into beta12 030 (both
translations already exist; nothing to translate).

### D12 — `comicOffset` formula wrong: hit-testing off by viewportWidth/4

**Observation.** beta12 020 patch line 151:
`int comicOffset(int physical) const { return physical * (viewportWidth / 2); }`
(applied `column_view.h:439`). beta11 020 patch :281-284:
`return (physical * viewportWidth / 2 + (physical + 1) * viewportWidth / 2 - viewportWidth) / 2;`
(applied `column_view.h:400-403`). Call sites are identical:
`column_view.h:248` (`point.x -= comicOffset(physical)` in `getNodeByPoint`)
and `:300` (`point.x += comicOffset(...)` in `docToWindowPoint`). The draw
side, `engine_document_comics.cpp:140-143`, computes
`offset = (left + right - size.width()) / 2` with
`left = physical * width / 2`, `right = (physical + 1) * width / 2` —
byte-identical between beta11 and beta12 (the file is fork-new in both 020
patches, absent from both pristine trees).

**Confirmed mechanism (math).** The beta11 expression is algebraically the
draw-side offset: for `physical` 0/1 it evaluates to `{-vw/4, +vw/4}`. The
beta12 expression evaluates to `{0, +vw/2}` — a constant error of `+vw/4` in
both halves. Drawing places the layer at `screen = layer + offset_draw`, so a
correct hit-test needs `comicOffset == offset_draw`:

- beta11: `layer = screen − offset_draw` — correct.
- beta12: `layer = screen − {0, vw/2}` = correct `− vw/4` → **taps resolve
  vw/4 px to the left** of the tap in layer space.
- `docToWindowPoint` (inverse): returns window points **vw/4 px to the
  right** of correct.

Origin: retarget `08a75ded` added the call sites with no definition (a
compile break); fix `76816ef8` added the declaration with the simplified
formula (quoted in its commit message);
`platforms/beta12/AUDIT-post-f5ff0b7.md` A1 documents the lost declaration
hunk but not the formula change.

**Hypothesis.** Transcription simplification during the fix, not an
intentional redesign — draw side and call sites were left untouched, so
rendering stays correct while input mapping is wrong. Affects **2-page comic
spreads only** (single-page comics use the `singleComicRect` path; the
screen-space `comicImageRects` bounds check at `column_view.h:245-248` still
filters taps outside the image). Expected error magnitude `vw/4` (≈420 px at
vw = 1680 landscape, ≈316 px at vw = 1264): on a spread, taps on the left
portion of either half miss the image node, taps on the right portion resolve
to the left-shifted position (link taps, selection anchors).

**Proposed remedy.** Restore the beta11 expression in the beta12 020 patch
(one line, patch :151). Device-verify comic-spread tap/selection x-mapping
before and after (expect the vw/4 shift to disappear).

### D13 — 070 search gates lost (whole-book search during startup slice)

**Observation.** beta11 070 adds two gates in
`src/engine/blaze/adapter/reader_text.cpp`:

1. :2416-2433 — `if (cursor.prepareWholeBook && (windowFirst_ >= 0 || fb2StartupSlice_))`
   calls `prepareFullDocument(current)`; when the document is not ready it
   **blocks results** (`return result;`) with the comment: block instead of
   falling back to the prefix/window layout "whose page map covers only the
   loaded slice: the panel keeps showing the search-in-progress status and
   retries".
2. :2577-2578 — `if (fb2StartupSlice_ && !fullDocumentReady()) return {};`
   in `searchDetails` (comment: `estimatedBookPage`/`getBookmarkPage` would
   map hits to wrong pages).

beta12's 070 patch has **zero** `reader_text` hunks. `searchText`
(:2493) requires `cursor.useWholeBook && fullDocumentReady()` and otherwise
sets `cursor.useWholeBook = false` (:2499) → immediate slice fallback — no
prepare step, no blocking. `searchDetails` (:2630) has no startup-slice
guard. `prepareWholeBook` was renamed to `useWholeBook`; `fb2StartupSlice_`
survives only at :2012; `prepareFullDocument` exists
(`engine_document.h:255`) but is never called from `searchText`.

**Confirmed mechanism.** During a startup slice or windowed layout, a
whole-book search in beta12 never triggers the background full-document
build, silently searches the loaded slice, and maps pages with the slice
page map — exactly the wrong-page/incomplete-results failure beta11's comment
describes; `searchDetails` can return slice-mapped details for the same
reason. The beta11 gate is patch **064** (`fb2-prefull-search-block`,
together with 063/065), device-confirmed by the user in beta11 (run118) and
part of the consolidated 070 — the beta12 retarget dropped its `reader_text`
hunks (beta12 070 has zero `reader_text` hunks), so D13 is a lost port of an
already-accepted patch, not a new feature request.

**Hypothesis.** Reproduces the beta11-era search defect these gates were
written for: on a large FB2 opened with a startup slice, whole-book search
returns partial hits and/or incorrect page numbers instead of
"in progress → complete". Likely user-visible on the first search after open.

**Proposed remedy.** Port both gates onto the beta12 API (`useWholeBook`,
existing `prepareFullDocument`, `fb2StartupSlice_`) into the patch that owns
`reader_text.cpp` (**020-fb2-engine-core**); extend a lifecycle search test
(D10) to cover the startup-slice path.

## 4. Resolved during triage (do not re-report)

- Initial draft items **10** and **13** are resolved: the appearance-settings
  fork keys are present at `preferences.cpp:8/:32/:60/:197`, and the
  geometry-only item was confirmed benign.
- `previewPage = {}` (pristine beta12 `appearance_controller.cpp:315`),
  `captureBookCoordinates` second call (`book_opening_pipeline.cpp:69`),
  `frameImage` (`:96`), `readToken` → `powerBookToken` (upstream rename) —
  not fork losses.

## 5. Verified OK — false positives, do not re-report

Line-parity misses that resolve to upstream renames, moves, file splits or
formatting (all re-checked against pristine trees this session):

- **features.h** — path move `src/reading/` → `src/settings/`; the fork's
  `ResetRule` table refactor was not ported, but the inline `normalize()` in
  beta12 performs the same removals (incl. `marks_sort`) — behavior-equivalent;
  `disable_dark_mode`/`disable_comics`/`DarkMode`/`Comics` present (`features.h:9/:21-23`).
- **API renames:** `readerStyle(...)`→`setTreeLook(..., looks::...)`
  (about_page, chapter_contents, highlight_palette, stats_cell, settings
  `settingsTitle`), `.arg` chrome/labelText→`looks::font(...).padded(...)`
  (settings_panel :818/:822), `wordsInMainText`→`mainWordRange`
  (reader_word_counts :274), `line-height:%2%`→`-cr-reader-line-height` with
  fork selector args kept (`reader_fork_styles.cpp:4`, engine_document
  :1787-1788), `previewPage`, italic `.arg(font.italic())` → Look
  `.slanted(italic)` (opening), `appearance::keys.size()==41`→`==45`
  (upstream +4 keys), `standaloneMonthName`, `ribbonGap` (line wrap),
  `dayName`/`countedUnit`/`pluralSuffix`, `statisticFont`
  (`activity_charts.cpp:698`, `activity_view.cpp:81/:431/:762`,
  `stats_cell.h:130`), `fittedLocaleFont`/`elideInterfaceText`
  (`sleep_design_style.cpp:67-74`), RU `<br>` (`sleep_design_style.cpp:213-215`).
- **File splits (upstream):** activity_view → activity_charts +
  activity_style; sleep_designs → sleep_design_style; settings debug language
  → `settings/debug_page.cpp:2/:26/:82`; `captureSleepScreen` →
  `portraitSleepSnapshot`/`storage::writeSleepSnapshot`;
  `closeWithoutSaving`/`hideBookOnSleepScreen` → sleep_controller
  `captureExit` + host_lifecycle paths; `localeReadingFamily`
  (`sleep_controller.cpp:362`); `previewPage = {}`.
- **Upstream removals:** `UnhintedFonts` (pristine-beta12 = 0, replaced by
  hinting-preference handling).
- **Upstream forms (not fork losses):** navigation `gap = bluetoothGap`
  (pristine-beta12 :800/:993-995), `pageColumns`/`screenPage` (dead in beta11
  too — zero callers in both trees), `local_resources`
  `inspected.size() != 8 && != 64` (accepts CRC-32 + SHA-256 — the 080
  equivalent folded into 040/070, correct), `recordSuspendDecision`
  (:610/:636), `exitSleepSnapshot` (upstream beta11 already), engine_document
  two page-bounds lines (subsumed by fork `hasChapterPlace` early-return
  `:2811` — the `fb2StartupSlice_` guard is present in beta12-full and absent
  from pristine).
- **Present but reorganized:** `comicCenters`/`comicImages`/`firstPage`
  (`column_view.h:433-434`, param rename), comic helpers
  (`column_view.h:73-74/:126-179/:433-434`), `annotationStyleSection`
  (`reader_annotations.cpp:367-368`), `home_sleep` cover-fallback
  (`:527-546`), reader_session fork delta, `kobalt-system-sha256`
  (`engine_document.cpp:463`), `client.check` (`transaction.cpp:278`),
  `fork_text_preset_names.h`, update flag/URL (`update/CMakeLists.txt:38/:30`),
  `statusToggle->hide` (moved to `navigation_zen.cpp:423` — but see D1),
  `placeStandardToolbar`/`placeZenToolbar` null-guard the actions vector,
  `forkui::styleToolbarAction`/`restoreToolbarAction` null-guard (safe with
  nullptr darkTheme/comics), applied-tree `git diff --check` 3 benign hits.

## 6. Device evidence status

- `8419a4c` **launches** on device (user-stated). Not device-accepted; no
  behavior sign-off beyond launch. CI green (§2) is not device acceptance.
- Crash reports: `external/reports/archive/beta12/6e242c9/` — `stack_02.log`
  (SEGV_MAPERR `QWidget::setGeometry` from `kobalt.so`), `stack_00.log`
  (SEGV_ACCERR `QWidget::setAttribute`), nickel SIGSEGV device-local
  2026-12-15 00:57:39 / 00:59:59, `.previous = f995eb9`;
  `external/reports/archive/beta12/71516ea/events.jsonl` — 122 events, 3 clean opens.
- Chain: `6e242c9` (added toolbar buttons + return title + comics sync) →
  `71516ea` (revert comics sync) → `8419a4c` (revert toolbar buttons +
  return title).
- **Hypothesis (unconfirmed):** the crash originated in the reverted
  additions (widget geometry/attribute calls on the added toolbar/return-title
  path). D1's uninitialized `statusToggle` is a latent UB candidate but is
  identical in the crashing and launching builds, so it does not explain the
  difference. Root-cause before re-adding anything (D3/D5 remedies).

## 7. Attribution (planned 090) — still open

No fork-name/About-screen attribution exists in `beta12-full` src (repo-wide
`attribution` grep → dictionary `attributionColor` only). Upstream `288a2bd`
("Rules for forks") requires README + About attribution; beta12 README still
lists this as planned patch 090. Not started.

## 8. Validation performed / unrun

**Performed:** patch SHA-256 16/16; en/ru 2123/2123; scripts unittest 6 OK;
patch-series 15 OK + 1552 runtime files identical; `git diff --check` on this
change; exported-tree line-parity triage (0 residual); CI runs cited in §2.

**Unrun (reported per AGENTS:103-105):** local build/test — `cmake`, `qmake`,
`docker` absent; `platforms/strings.cmake` + `platforms/strings-test.cmake`
need cmake; `bash platforms/ci/test.sh` path does not exist. Also unrun:
lifecycle/desktop/fork unit tests (no beta12 lane — D8), device verification
of D12 (comic-spread tap mapping), D5 (return title), D13 (startup-slice
search). Device acceptance has not started for beta12.

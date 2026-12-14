# Beta.12 Patch Audit Results

**Date**: 2026-11-23
**Commit**: `63e289d6` (on branch `arena/83c6bb75-kobalt-ru`)
**Scope**: Thorough audit of all 7 beta.12 patches (010–070) against 28 beta.11 patches

## Summary

Audited all 7 beta.12 retargeted patches against the original 28 beta.11 patches.
Found and fixed **17 missing changes** across patches 030 and 060.
One test file (`reader_controls`) requires manual porting due to beta.12 API changes.

---

## Fixed Issues

### Patch 030 — Reader UI + Fork Features (7 fixes, 6 files)

#### 1. rows.cpp — italic list row label support lost
- **File**: `src/ui/controls/rows.cpp:259`
- **beta.11**: Changed `.slanted(false)` to `.slanted(font.italic())` so list row labels
  respect the font's italic attribute
- **beta.12 before fix**: Hardcoded `.slanted(false)` — italic labels rendered upright
- **Fix**: `.slanted(false)` → `.slanted(font.italic())`

#### 2. text_presets.cpp — locale font substitution lost
- **File**: `src/settings/text_presets.cpp` (was `src/reading/text_presets.cpp`)
- **beta.11**: `defaultFontFace` → `localeDefaultFontFace()`, `"NV Ancizar Serif"` →
  `localeBookishFontFace()`, wrapped faces in `localeReadingFamily()`
- **beta.12 before fix**: Raw `defaultFontFace` and `"NV Ancizar Serif"` — Russian presets
  showed Latin fonts instead of locale-appropriate faces
- **Fix**: Applied all locale substitutions (fromJson, examples, capture)

#### 3. text_presets_controller.cpp — display names + locale faces lost
- **File**: `src/app/reader/controllers/text_presets_controller.cpp`
- **beta.11**: `preset.name` → `textpresets::displayName(preset)`, `defaultFontFace` →
  `localeDefaultFontFace()` in presetView and sampleRequest
- **beta.12 before fix**: Raw `preset.name` and `defaultFontFace`
- **Fix**: Added includes, applied displayName + localeDefaultFontFace (2 call sites)

#### 4. look.h — brand pixelSize locale correction lost
- **File**: `src/ui/style/look.h:341`
- **Root cause**: `brandFont()` applies `* .85` pixel reduction for Russian (patch 020),
  but `looks::brand()` used raw `pixels` — the locale optical correction was lost
- **beta.11 solution**: Added `styles::heading()` that used `brandFont().pixelSize()`
- **Fix**: `looks::brand()` now uses `brandFont(pixels, false).pixelSize()` instead of raw
  `pixels`. This automatically fixes ALL callers of `looks::brand()` (settings_panel,
  activity_view, bookmark_list, word_list, sleep_editor, etc.) without individual changes

#### 5. look.h — wordmark Look missing
- **File**: `src/ui/style/look.h:352`
- **beta.11**: `styles::wordmark()` used `wordmarkFont()` (Instrument Serif — same in all
  languages) for the app name
- **beta.12 before fix**: About page used `looks::brand()` (locale serif) — wordmark
  rendered in NV Ancizar Serif instead of Instrument Serif for Russian
- **Fix**: Added `looks::wordmark(int pixels)` using `wordmarkFont(pixels).family()`

#### 6. look.cpp — interface italic propagation lost
- **File**: `src/ui/style/look.cpp:54`
- **beta.11**: Global reader stylesheet included `font-style:italic` when
  `interfaceFont().italic()` was true (Shantell Sans + Russian → italic)
- **beta.12 before fix**: `rootLooks().all` did not set `.slanted()` — italic interface
  font attribute was silently dropped for all reader widgets
- **Fix**: Added `.slanted(interfaceFont().italic())` to `rootLooks().all`

#### 7. about_page.cpp — wordmark font wrong + fork_presentation path
- **File**: `src/app/about/about_page.cpp:135`
- **Fix**: `looks::brand()` → `looks::wordmark()` for wordmark label
- **File**: `tests/model/fork_presentation.cpp` → `tests/unit/ui/fork_presentation.cpp`
  (beta.12 test directory layout: `tests/model/` → `tests/unit/{subdir}/`)

### Patch 060 — Build Integration (10 test registrations + 4 area patterns)

#### 8. Missing test registrations in regressions.cmake
10 test files existed in the source tree but were never compiled or run because they
were not registered in `kobalt_regressions()`:

| Test | Group | Path |
|------|-------|------|
| strings_locale | model | support/strings_locale |
| fb2_cache_session | resource | publication/fb2_cache_session |
| fb2_engine | engine | engine/fb2_engine |
| comics_layout | engine | engine/comics_layout |
| comics | engine | engine/comics |
| format_semantics | engine | engine/format_semantics |
| comics_ui | component | ui/comics_ui |
| ru_control_ui | component | ui/ru_control_ui |
| debug_language_ui | component | support/debug_language_ui |
| fork_presentation | component | ui/fork_presentation |

#### 9. Missing area patterns in areas.cmake
4 ctest area labels were missing, preventing `ctest -L` filtering:
- `reading:^model[.](fb2-cache-session|fb2-binary-index)$`
- `reading:^engine[.](fb2-engine|comics-layout|comics)$`
- `settings:^component[.](ru-control-ui|comics-ui|debug-language-ui|fork-presentation)$`
- `settings:^model[.]strings-locale$`

---

## Remaining Item (Not Fixed)

### reader_controls test — needs API porting
- **beta.11**: `tests/model/reader_controls.cpp` (75 lines) tested toolbar composition,
  feature defaults (Activity/DarkMode/Comics), navigation cells, and styleSheet preservation
- **beta.12**: Test file was not ported. Source changes from `040-reader-controls-settings`
  were merged into beta.12 030, but the test was dropped
- **Why not fixed**: Requires deep API adaptation — beta.12 replaced `setStyleSheet()`
  with the `Look` system, refactored `Navigation` to use `ui::Look` instead of `QString`,
  and `ToolbarComposition`/`ButtonPaintMode` may have changed
- **Impact**: Regression coverage for reader toolbar/controls is missing

---

## Verified Correct (No Action Needed)

### User's specific examples
- **equationImage** — present at `src/engine/blaze/adapter/page_draw_buffer.h:13` ✅
- **captureChapters** — present; `captureBookCoordinates` extracted and expanded ✅
- **twoLines** — present at `src/app/reader/panels/stats_cell.h:16` ✅
- **Navigation setLook** — `fork_navigation.h/cpp` uses `ui::Look` with `ui::ownLook()`/`ui::setLook()` ✅

### Beta.11 patch consolidation verification
All 28 beta.11 patches were accounted for:

| Beta.11 Patch | Status | Merged Into |
|---------------|--------|-------------|
| 000-disable-upstream-updates | ✅ merged | 060 (fork_update_guard) |
| 010-ru-localization | ✅ direct | 010 |
| 020-fb2-engine-core | ✅ direct | 020 |
| 020-publication-resources | ✅ merged | 020 |
| 030-engine-integration | ✅ merged | 020 |
| 030-reader-ui | ✅ direct | 030 |
| 034-session-hybrid | ✅ merged | 020 |
| 035-standby-count-regression | ✅ merged | 030 |
| 040-fb2-binary-access | ✅ direct | 040 |
| 040-reader-controls-settings | ✅ merged | 030 (source only, test missing) |
| 050-fb2-gate-telemetry | ✅ direct | 050 |
| 050-presentation | ✅ merged | 030 |
| 055-fb2-binary-reader | ✅ merged | 020 |
| 056-fb2-close-checkpoint | ✅ merged | 020 |
| 057-fb2-index-memo | ✅ merged | 040 |
| 058-fb2-persistent-index | ✅ merged | 020 |
| 059-fb2-preload-inspection | ✅ merged | 040 |
| 059a–059g (7 FB2 gate patches) | ✅ merged | 040/050 |
| 060-build-integration | ✅ direct | 060 |
| 063-fb2-prefull-search-page | ✅ intentionally dropped | — (dropped in 070) |
| 070-fb2-optimizations | ✅ direct | 070 |
| 080-crc32-fingerprint | ✅ merged | 040/050 |
| 081-crc32-font-checksum | ✅ merged | 020 |

### Other patches (010, 020, 040, 050, 070)
Quick scan for locale/font references showed no discrepancies:
- 010: 202 vs 203 (beta.12 has more) ✅
- 020: 18 vs 18 ✅
- 040: 0 vs 0 ✅
- 050: 18 vs 18 ✅
- 070: 0 vs 0 ✅

### Patch application verification
All 7 patches (010–070) apply cleanly in sequence on beta.12 upstream.
Full stack verified: `git apply --check` = exit 0 for all patches.

---

## Root Cause Analysis

The missing changes fall into two categories:

### 1. Architecture adaptation gaps (030 patch)
During retargeting, beta.11's CSS-based `styles::` functions were mapped to beta.12's
`Look`-based system. The mapping was incomplete:
- `styles::heading()` → `looks::brand()` but without the `brandFont().pixelSize()` correction
- `styles::wordmark()` → not mapped at all (about page kept `looks::brand()`)
- `styles::reader()` italic → `rootLooks()` but without `.slanted(interfaceFont().italic())`
- `styles::brand()` pixelSize → `looks::brand()` but using raw `pixels`

**Key insight**: The `looks::brand()` fix at the Look level automatically resolves the
brand→heading issue for ALL callers (Issue 4 from earlier audit), making individual
file changes unnecessary.

### 2. Test registration gaps (060 patch)
The beta.12 build system uses `file(GLOB_RECURSE)` for source discovery, so source
files are automatically included. But test files still need explicit registration in
`kobalt_regressions()`. During retargeting, the test files were created (in 020/030)
but their registrations were not carried over from the beta.11 060 patch.

# Beta.12 Patch Refactor & Test Audit

**Date**: 2026-11-23
**Branch**: `arena/83c6bb75-kobalt-ru`
**Scope**: Patch regrouping + test verification including `reader_controls`

## Summary

Regrouped locale/font infrastructure from patch 030 into patch 010 (fixing a
dependency violation), fixed broken tests (`fork_presentation.cpp`), ported the
`reader_controls` test to beta.12, and regenerated the 060 patch to eliminate
duplicate sections inherited from the audit phase.

---

## Patch Regrouping

### Problem: Locale/font infrastructure split across patches

The locale/font infrastructure was split between patches 010 and 030:
- **010** had: `fonts.cpp/h`, `locale_font_roles.h`, `string_locale.h`,
  `wordmarkFont()`, `brandFont()`
- **030** had: `locale.cpp/h`, `look.h/cpp`, `private_text.cpp`, `rows.cpp`,
  `text_presets.cpp`, `text_presets_controller.cpp`, `fork_text_preset_names.h`

This created a **dependency violation**: patch 010 added `#include "support/locale.h"`
to `android/main.cpp`, `desktop/main.cpp`, and `reader_coordinator.cpp`, but
`locale.h` was created in patch 030. Code after just 010 could not compile.

### Fix: Moved 9 files from 030 → 010

| File | Type | Why it belongs in 010 |
|------|------|-----------------------|
| `src/support/locale.h` | new | Locale detection — foundational localization |
| `src/support/locale.cpp` | new | Locale detection implementation |
| `src/reading/fork_text_preset_names.h` | new | Preset display names (locale-aware) |
| `src/ui/style/look.h` | mod | `looks::brand()` pixelSize, `looks::wordmark()` |
| `src/ui/style/look.cpp` | mod | `rootLooks()` interface italic propagation |
| `src/ui/style/private_text.cpp` | mod | Locale font file resolution (Russian serif) |
| `src/ui/controls/rows.cpp` | mod | Italic list row label support |
| `src/settings/text_presets.cpp` | mod | Locale font substitution for presets |
| `src/app/reader/controllers/text_presets_controller.cpp` | mod | Locale fonts + display names |

All dependencies are satisfied within 010 or the beta.12 base. No 020 dependency.

### Result: Patch file counts

| Patch | Before | After | Change |
|-------|--------|-------|--------|
| 010-ru-localization | 35 | 44 | +9 (locale/font infra) |
| 030-reader-ui | 90 | 81 | -9 (moved) +1 (reader_controls) -1 (merged about_page dup) |
| 060-build-integration | 18 | 16 | -2 (deduplicated regressions.cmake + areas.cmake) |

---

## Test Fixes

### `fork_presentation.cpp` — compilation errors fixed

The test was ported from beta.11 but not adapted to the beta.12 Look API:

1. **`QString` → `ui::Look`**: `styleToolbarAction()` takes `ui::Look&`, not
   `QString&`. The test used `QString savedStyle` — would not compile.
   Fixed to use `ui::Look savedLook` and `ui::ownLook()` for comparisons.

2. **`controls.darkTheme` / `controls.comics` removed**: `ToolbarComposition`
   in beta.12 does not have `darkTheme` or `comics` fields (they moved to
   `Navigation`'s private state). Removed from the test's `actionTargets` array.

3. **`setStyleSheet()` → `ui::setLook()`**: Navigation saves/restores looks via
   the Look system, not style sheets. Updated all style assertions to use
   `ui::ownLook()` comparisons.

4. **Mask values adjusted**: Reduced from 8 targets (6-bit mask) to 6 targets
   (4-bit mask). Mask values changed from `{0, 63, 21, 42}` to `{0, 15, 5, 10}`.

### `reader_controls.cpp` — ported from beta.11

New test at `tests/unit/ui/reader_controls.cpp` (75 lines). Adapted to beta.12:

| beta.11 approach | beta.12 approach |
|-----------------|-----------------|
| `ToolbarComposition.darkTheme` / `.comics` | Test `forkui::styleToolbarAction()` directly |
| `setStyleSheet()` / `styleSheet()` | `ui::setLook()` / `ui::ownLook()` |
| `reader/page_navigation.h` | `settings/page_navigation.h` |
| Navigation borrows external buttons | Navigation owns buttons internally; test helpers directly |

Test covers:
1. Feature defaults: Activity, DarkMode, Comics enabled
2. Comics feature independence
3. `reverseSwipesKey` = "reverse_page_swipes"
4. `forkui::styleToolbarAction` / `restoreToolbarAction`: look save/restore,
   paint mode (ToolbarSquare → ToolbarCell → ToolbarSquare), geometry
5. Button icon state: `iconShowsStateWithoutFill()`, on/off glyph distinction,
   dark-theme glyph non-null

### `060-build-integration.patch` — duplicate sections removed

The audit phase appended audit diffs to 060, creating duplicate `diff --git`
sections for `tests/regressions.cmake` and `tests/areas.cmake`. This caused
`git apply` to silently skip the audit additions (including all test
registrations). Regenerated the patch from a clean pre-060 → post-060 diff.

### Test registrations verified

All 11 fork tests are registered in `regressions.cmake`:
- `strings_locale`, `fb2_cache_session`, `fb2_engine`, `comics_layout`,
  `comics`, `format_semantics`, `comics_ui`, `ru_control_ui`,
  `debug_language_ui`, `fork_presentation`, `reader_controls`

Area patterns in `areas.cmake` include `reader-controls`.

---

## Verification

All 7 patches apply cleanly in sequence on beta.12 base (exit=0 for all).
No duplicate file sections in any patch.

# Beta 12 Migration Plan

**Fork:** `Mutaracha/kobalt_ru` (Kobalt RU — FB2 + Russian localization fork)
**Target upstream:** `nicoverbruggen/kobalt` @ `v1.0-beta.12`
**Pinned commit:** `288a2bdb7bb4019a6ee005e9c461b4933c4aa8cc` ("Rules for forks")
**Previous base:** `9f74370fb41571bc3a338cf979699077067d9c0d` (beta.11)
**Date:** 2026-11-23

---

## 1. Executive summary

Beta 12 is the largest upstream release since this fork began. Between the
beta.11 and beta.12 tag commits there are **413 commits** touching
**1 434 files** (+276 346 / −82 398 lines, much of the volume being bundled
hyphenation patterns). The release adds Kindle and PocketBook as first-class
platforms, reorganizes the entire source tree, rewrites the reader session and
window controllers, and — critically for this fork — adopts CRC-32 checksums
for font layout keys (the same approach our patch 081 already implemented).

**No beta.11 patch applies cleanly to the beta.12 base.** Every patch in the
series (010–081) references at least one source path that was moved or deleted
by the beta.12 tree reorganization. This is a re-base migration, not a
fast-forward: each patch must be re-targeted to the new paths and re-checked
against the rewritten context.

The good news is that the fork's *content* (FB2 engine, RU strings, CRC-32
fingerprint work) is largely orthogonal to upstream's changes — the conflicts
are overwhelmingly **path and context drift**, not competing logic. Two of our
patches (080, 081) are now partially or wholly redundant because upstream
landed the same CRC-32 work. The bookmark-store regex fix from patch 080 is
still needed: upstream beta.12 still has the `^[0-9a-f]{64}$`-only regex that
caused our shutdown hang, and its surrounding context is byte-identical, so
that hunk carries forward unchanged.

**Recommended posture:** treat beta.12 as a fresh platform profile
(`platforms/beta12/`) with an initially-empty patch series that is populated
incrementally as each beta.11 patch is re-targeted and validated in CI. The
beta.11 profile stays frozen as the last known-good build.

---

## 2. Beta 12 release analysis

### 2.1 Features relevant to this fork

| Feature | Upstream impact | Fork impact |
|---|---|---|
| Kindle + PocketBook support | New `src/hosts/kindle/`, `src/hosts/pocketbook/`; universal packages | Out of scope for RU fork (Kobo-first), but the new host layout affects our path mapping |
| Faster book opening | Cover thumbnail reuse, chapter-at-a-time opening for large books | Interacts with our FB2 opening/gate telemetry (patches 040/050/070) |
| Improved search | Whole-word, case-sensitive, hybrid-mode search; `search_panel.cpp` +440/−143 | Our patch 070 modifies `search_panel.cpp` — needs re-context |
| Expandable definitions/footnotes | Footnote/link rendering changes in `reader_links.cpp`, `reader_text.cpp` | Our patch 020 touches reader text/links |
| Larger interface text / word spacing | Appearance + style changes | Our patches 010/030 touch appearance/style |
| Two-finger highlight toggle | Selection/annotation ownership rewrite | Our patch 030 touches annotations |
| Gesture controls, standalone mode | Lifecycle/navigation changes | Our patches 030/050 touch lifecycle |
| Background saves | `bookmark_store.cpp` refactored to `storage::writeFileAtomically` | Directly affects patch 080's file |
| **CRC-32 font layout keys** | Upstream commit `6ae995c7f` adds `layoutFontChecksum()` — **identical** to our patch 081 | **Patch 081 is now redundant for `layoutFontDigest()`; the `initializeFonts()` identity part targets our own earlier-patch code** |
| Fork attribution rules | Commit `288a2bd` adds "Rules for forks" to AGENTS.md/LICENSE/README.md | **New requirement: README notice + About-screen attribution** |

### 2.2 Full changelog reference

The complete upstream changelog is at
`https://github.com/nicoverbruggen/kobalt/compare/v1.0-beta.11...v1.0-beta.12`.

### 2.3 Fork attribution requirement (commit 288a2bd)

The beta.12 tag commit itself only adds fork attribution rules. It requires:
- A different app name (we already use `kobalt_ru` / "Kobalt RU").
- A fork notice at the **top of the README**.
- Fork identification on the **About screen**.
- A link back to upstream Kobalt in the README.

Our fork already has `src/app/about/fork_about.cpp` and a fork notice
mechanism (patch 030). This needs to be verified against the beta.12
about-screen layout and the README re-stated at the top.

---

## 3. Upstream code changes affecting our patches

### 3.1 Source tree reorganization (affects ALL patches)

Beta.12 moved platform source out of `platforms/` into `src/hosts/`, hoisted
build scripts into `cmake/` and `tools/`, and split the flat `tests/model/`
directory into `tests/unit/` (with subdirectories) and `tests/integration/`.

**Path migration map (beta.11 → beta.12):**

| beta.11 path | beta.12 path | Notes |
|---|---|---|
| `platforms/android/main.cpp` | `src/hosts/android/main.cpp` | |
| `platforms/desktop/main.cpp` | `src/hosts/desktop/main.cpp` | |
| `platforms/kobo/common/*.cpp` | `src/hosts/kobo/common/*.cpp` | coordinator, lifecycle, sleep, standby, publication |
| `platforms/kobo/nickel-qt5/*.cpp` | `src/hosts/kobo/nickel-qt5/*.cpp` | controller, publication, refresh, progress |
| `platforms/kobo/nickel-qt6/*.cpp` | `src/hosts/kobo/nickel-qt6/*.cpp` | |
| `platforms/kobo/update/*` | `src/hosts/kobo/update/*` | CMakeLists, download, transaction |
| `platforms/*.cmake` | `cmake/*.cmake` | shared-inputs, source-info, strings, strings-test |
| `platforms/desktop/CMakeLists.txt` | root presets (`CMakePresets.json`) | desktop build moved to root presets |
| `src/reading/features.h` | `src/settings/features.h` | |
| `src/reading/text_presets.cpp` | `src/settings/text_presets.cpp` | |
| `src/app/reader/settings/acknowledgments.cpp` | `src/app/about/acknowledgments.cpp` | |
| `src/scenario/` | `tools/scenario/` | |
| `tests/model/*.cpp` | `tests/unit/{publication,reading,assets,hosts,…}/*.cpp` | split by feature |
| `tests/model/diagnostics.cpp` | `tests/integration/desktop/diagnostics.cpp` | |
| `tests/android/` | (removed / folded into `tests/unit/hosts/`) | |

**New top-level directories:** `cmake/`, `tools/`, `src/hosts/`, `src/model/`,
`src/settings/`. **New hosts:** `kindle/`, `pocketbook/`.

### 3.2 Content changes to files our patches modify

| File | beta.11→12 diff | Affects patches | Nature |
|---|---|---|---|
| `src/engine/blaze/adapter/engine_document.cpp` | +611 / −78 | 020, 040, 070, **081** | Heavily extended; upstream added `layoutFontChecksum()` (same as our 081) |
| `src/engine/blaze/adapter/engine_document.h` | +153 / −15 | 020, 040 | Interface growth |
| `src/engine/blaze/adapter/reader_source.cpp` | +540 / −67 | 020, 040, 050, 070 | Major extension |
| `src/engine/blaze/adapter/reader_source.h` | +7 / −1 | 020, 040 | |
| `src/reading/reader_session.cpp` | +735 / −2795 | 030, 050 | **Rewritten** — net −2060 lines (ownership refactor) |
| `src/app/reader/window/reader.cpp` | +895 / −1790 | 030, 050 | **Rewritten** — net −895 lines |
| `src/app/reader/panels/search_panel.cpp` | +440 / −143 | 070 | Whole-word/case search added |
| `src/engine/blaze/adapter/reader_text.cpp` | +109 / −36 | 020, 070 | Line-break word boundary fixes |
| `src/reading/opening_job.cpp` | +49 / −40 | 040, 050, 070 | |
| `src/publication/local_resources.cpp` | +27 / −9 | 040, 050, 070, **080** | Upstream added `ResourceCache::MemberCrc` (CRC-32 of archive member) |
| `src/publication/publication.cpp` | +15 / −1 | 040, 050, 070 | |
| `src/publication/publication.h` | +3 / −0 | 040, 050, 070 | |
| `src/storage/bookmark_store.cpp` | +1 / −4 | **080** | `writeObject` → `storage::writeFileAtomically`; **regex unchanged** |
| `src/engine/blaze/adapter/reader_fb2.cpp` | unchanged | 020, 040 | Fork file — no upstream change |
| `src/publication/fb2_binary_index.cpp` | unchanged | 040, 050, 070, **080** | Fork file — no upstream change |
| `src/publication/fb2_binary_document.cpp` | unchanged | 040, 050, 070, **080** | Fork file — no upstream change |
| `src/publication/publication_fb2.cpp` | unchanged | 040, 050, 070, **080** | Fork file — no upstream change |

> Files marked "Fork file" are created by our own patches and do not exist in
> upstream at all (upstream Kobalt is EPUB-only). They appear as "missing" when
> a patch is tested in isolation against a pristine beta.12 tree; that is
> expected, not an incompatibility.

---

## 4. Patch-by-patch migration assessment

Each patch was tested with `git apply --check` against a pristine beta.12
archive, both independently and as a cumulative stack. The table below records
the independent-application result and the reconciliation plan.

Legend: **✓ clean** · **◐ re-target** (paths moved, content compatible) ·
**✗ rework** (context/rewrite conflict) · **⊘ redundant** (upstream landed it)

| # | Patch | Result | Root cause | Action |
|---|---|---|---|---|
| 010 | ru-localization | ◐ | 6 modified files moved (`main.cpp`, `reader_coordinator`, `reader_controller`, `highlight_store`); `assets/manifest.json` context drift | Re-target paths to `src/hosts/`; refresh `manifest.json`/`en.strings` context; RU strings/assets are additive |
| 020 | fb2-engine-core | ✗ | 7 platform/test files moved; `engine_document.cpp` +611/−78 and `reader_source.cpp` +540/−67 context drift on 30 hunks | Largest rework. Re-target paths; re-hunk against new `engine_document`/`reader_source`; FB2 engine files themselves are additive |
| 030 | reader-ui | ✗ | 17 files moved; `reader_session.cpp` (+735/−2795) and `reader.cpp` (+895/−1790) **rewritten**; 72 hunks fail | Hardest rework — UI ownership refactor. Many hunks must be re-derived against the new controller/window structure |
| 040 | fb2-binary-access | ✗ | 10 files moved; `local_resources.cpp` upstream CRC-32 member additions conflict; `reader_source.cpp` drift | Re-target; reconcile `local_resources.cpp` with upstream `MemberCrc`; FB2 binary files are additive |
| 050 | fb2-gate-telemetry | ✗ | 14 files moved; depends on 030/040 rework; `reader_session.cpp`/`reader.cpp` rewritten | Depends on 030+040; re-derive telemetry hooks against new session/window |
| 060 | build-integration | ◐ | 9 build files moved (`platforms/*.cmake`→`cmake/`, `platforms/desktop/CMakeLists.txt`→root presets, `update/*`→`src/hosts/kobo/update/`) | Re-target CMake/cmake paths; update presets; updater-guard test re-homed |
| 070 | fb2-optimizations | ✗ | 10 files moved; `search_panel.cpp` +440/−143 (whole-word/case search); `reader_text.cpp` +109/−36 | Re-target; our pre-full search block must coexist with upstream's new search options |
| 080 | crc32-fingerprint | ◐ | 7 files moved (FB2 fork files + `platforms/desktop/CMakeLists.txt` + test files); **`bookmark_store.cpp` regex hunk applies cleanly** (context byte-identical); `local_resources.cpp` CRC-32 member drift | **The critical regex fix carries forward unchanged.** Re-target FB2/test paths; reconcile `local_resources.cpp` `MemberCrc` |
| 081 | crc32-font-checksum | ⊘/◐ | 0 files moved; 2 context failures on `engine_document.cpp:230` — **upstream commit `6ae995c7f` already added an identical `layoutFontChecksum()`** | **`layoutFontDigest()` part is now upstream — drop it.** The `initializeFonts()` `kobalt-system-crc:` identity part targets code from our own earlier patches; verify whether that path still exists after 020/040 rework, else drop |

### 4.1 Detailed notes

**Patch 080 — the critical carry-forward.** The shutdown-hang root cause was
`BookmarkStore::bookKey()` rejecting 8-hex CRC-32 fingerprints. Upstream
beta.12 **still** has `static const QRegularExpression digest("^[0-9a-f]{64}$");`
at `bookmark_store.cpp:245`, and the surrounding `bookKey()` body is
byte-identical to beta.11. Our one-line regex fix
(`"^[0-9a-f]{8}$|^[0-9a-f]{64}$"`) therefore applies cleanly to beta.12 with no
context adjustment. The rest of patch 080 (CRC-32 fingerprint in
`fb2_binary_index`, `local_resources`, `publication_fb2`, tests, CMake) needs
path re-targeting and reconciliation with upstream's new
`ResourceCache::MemberCrc` in `local_resources.cpp`.

**Patch 081 — partial redundancy.** Upstream commit `6ae995c7f` ("Use CRC-32
and file size for layout keys of fonts without verified digests") added a
`layoutFontChecksum()` that is line-for-line identical to ours (64 KB buffer,
zlib `crc32`, returns `"size:crc"` hex). Upstream uses it only in
`layoutFontDigest()` for fonts without verified digests — exactly our change.
Our patch 081 *also* changed `initializeFonts()` to emit
`kobalt-system-crc:` identities instead of `kobalt-system-sha256:`; that code
originated in our own earlier patches (020/040), and upstream beta.12 has
**removed** `SetFontFileIdentity`/`kobalt-system` usage entirely. Conclusion:
in the beta.12 profile, patch 081 is **absorbed upstream** and should be
dropped (or reduced to whatever `initializeFonts()` identity change survives
the 020/040 rework).

---

## 5. New patches needed for beta.12

### 5.1 Fork attribution compliance (required by commit 288a2bd)

**New patch — `090-fork-attribution`:**
- Top-of-README fork notice with link to `nicoverbruggen/kobalt`.
- About-screen fork identification (verify `fork_about.cpp` against beta.12
  about layout; the about module moved `acknowledgments.cpp` to `src/app/about/`).
- LICENSE "Kobalt" name reservation acknowledgement.
- This is a **hard requirement** of the beta.12 tag commit.

### 5.2 Beta.12 feature adaptation (optional / deferred)

These are not required for parity with beta.11 functionality but are candidates
for future patches once the core stack is re-based:

- **Kindle/PocketBook host wiring** — only if the RU fork expands beyond Kobo.
- **Whole-word/case-sensitive search** — upstream already lands this; our
  patch 070's pre-full search block must simply coexist.
- **Expandable footnotes** — upstream lands this; our patch 020 reader-links
  hunks must coexist.
- **Word spacing / larger interface text** — upstream lands this; verify RU
  style samples still render.

No new FB2/CRC-32 patches are needed: our CRC-32 work (080, 081) is either
still-needed-and-clean (080 regex) or upstream-absorbed (081 font checksum).

---

## 6. Migration phases

### Phase 0 — Infrastructure (this patch series)
- [x] Create `platforms/beta12/` profile (series.json, migration.json, patches/)
- [x] Add `beta12` entry to `upstream.lock.json`
- [x] Create `.github/workflows/beta12.yml` (audit-only, mirrors beta11.yml)
- [x] Write this migration plan

### Phase 1 — Path re-targeting (mechanical)
- Re-target every `platforms/{android,desktop,kobo}/` → `src/hosts/` path.
- Re-target `platforms/*.cmake` → `cmake/`.
- Re-target `tests/model/` → `tests/unit/` (per-file subdirectory).
- Re-target `src/reading/{features,text_presets}` → `src/settings/`.
- Expected to resolve the bulk of "missing file" failures for 010, 060, 080.

### Phase 2 — Context reconciliation (per patch, ordered)
Re-derive hunks against rewritten upstream context, in dependency order:
1. **010** ru-localization — lowest risk, establishes RU asset baseline.
2. **020** fb2-engine-core — re-hunk against new `engine_document`/`reader_source`.
3. **040** fb2-binary-access — reconcile `local_resources.cpp` `MemberCrc`.
4. **050** fb2-gate-telemetry — depends on 020+040.
5. **070** fb2-optimizations — coexist with new search options.
6. **030** reader-ui — hardest; rewritten session/window; do last among core.
7. **060** build-integration — CMake/preset re-targeting.
8. **080** crc32-fingerprint — regex fix already clean; re-target remainder.
9. **081** — drop (upstream-absorbed) or reduce to surviving identity change.

### Phase 3 — New compliance patch
- **090** fork-attribution (required by beta.12 tag).

### Phase 4 — CI validation
- Each re-targeted patch pushed and validated via the beta12 workflow
  (audit + compile-candidate linux/qt5, same as beta11).
- No local build available (sandbox lacks cmake/qmake/Qt); all compilation in CI.
- Device acceptance deferred until the full stack compiles green.

### Phase 5 — Device acceptance
- Full beta.12 device test on Kobo (Qt5) once CI is green.
- Re-run the beta.11 device test checklist adapted for beta.12 features.

---

## 7. Risk assessment

| Risk | Severity | Mitigation |
|---|---|---|
| `reader_session.cpp` / `reader.cpp` rewrite breaks patch 030/050 telemetry hooks | High | Re-derive hooks against new ownership model; may need new insertion points |
| `local_resources.cpp` `MemberCrc` conflicts with our CRC-32 fingerprint | Medium | Upstream CRC-32 is for archive *members*; ours is for the *file*. Likely complementary — verify during 040 rework |
| Patch 081 identity change (`kobalt-system-crc:`) targets removed code | Low | Upstream removed `SetFontFileIdentity`; our identity change likely becomes moot — drop |
| Test directory split breaks build integration (060) | Medium | Re-home each test target to `tests/unit/` subdirectory; update CMake test lists |
| Fork attribution non-compliance blocks beta.12 tag alignment | Medium | Land patch 090 early in Phase 3 |
| Large diff (413 commits) hides subtle semantic conflicts | Medium | Rely on CI compile + test gates per patch; do not batch |

---

## 8. Decision: fork relationship

Per the standing user decision, the fork stays attached to upstream
(`nicoverbruggen/kobalt`). Beta.12's "Rules for forks" are satisfied by patch
090 (attribution), not by detaching.

---

## 9. Status

**Current:** Phase 0 complete. The `platforms/beta12/` profile exists with an
empty patch series (`status: planned`) and an audit-only CI workflow. The
beta.11 profile remains the active, known-good build. No beta.12 patch has been
re-targeted yet.

**Next action:** begin Phase 1 (path re-targeting) with patch 010.

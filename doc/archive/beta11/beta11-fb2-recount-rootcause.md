# Small-FB2 page recount after restart: root cause (log 5036699, runtime b46a8fd)

## Question

Why does the small FB2 (`035-1-HYBRID10.fb2`, 1.1MiB, 41 chapters)
show `Расчёт…` again right after a restart, even though its pages were
already calculated — is the bug in the counter display or in the open
logic?

## Short answer

**Open logic, not display.** The footer faithfully reports a
not-ready state; the state itself is wrongly not-ready. Two separate
phenomena share the symptom:

- **(P1) Retained reopen drops the ready whole-book document.**
  Every close→reopen of the sliced book discards the finished
  background `full_` build and recounts asynchronously, so the footer
  shows `Расчёт…` on every reopen. Proven from the log; the exact
  key/size flipper needs one instrumented run (see §5).
- **(P2) Post-reboot cold open misses the parsed cache.**
  The 10:52:07 open re-parses (7200ms) and recounts (142ms) although a
  good cache was written and hit in-session. The cache-file name is
  provably stable across the reboot, which contradicts the observed
  stale header — resolving this needs the device's `.cache` listing
  (see §6).

No counter-display bug was found: `percentTenths`/`chapterPagesPending`
correctly reflect prefix-shown + pages-pending.

## Evidence base

Same three uploads as the 059f device verdict
(`external/reports/b46a8fd/`, runtime b46a8fd). Small-book timeline
(`diagnostics fb2.zip`, main worker `6f944450`, build thread
`6c08e450`):

| UTC | event | telling fields |
|---|---|---|
| 10:43:38 | open 1, cold | slice, `document_cache_hit=false`, model 2406ms |
| 10:43:40 | layout check (main) | reject, saved style 0 / sheet 265054395 |
| 10:43:40 | chapter-count | ready=false, 0 chapters, 9.2ms |
| 10:43:48 | build #1 plan (bg) | cache miss, same stale reject |
| 10:43:52 | `full-document-ready` | from_cache=false, 658 pages |
| 10:44:03 | close #1 save | saved=true, 285ms (real serialize via ready `full_`) |
| 10:44:20 | open 2, retained | chapter-count ready=false, 0 chapters, 10.5ms |
| 10:44:37 | build #2 plan (bg) | **cache HIT**, sheet 265054875 |
| 10:44:37 | `full-document-ready` | from_cache=true, 658 pages |
| 10:44:42 | close #2 save | saved=true, 1ms (nothing to do) |
| 10:44:51 | open 3, retained | chapter-count ready=false, 0 chapters, 10.6ms |
| 10:45:01 | build #3 plan (bg) | **cache HIT** |
| 10:45:05 | close #3 save | saved=true, 1ms |
| 10:45:09 | open 4, retained | chapter-count ready=false, 0 chapters, 12.9ms |
| 10:45:16 | close #4 save | **rejected `incomplete-prefix`**, saved=false |

Post-reboot (`diagnostics fb2 large.zip`, same book, 41 chapters):

| UTC | event | telling fields |
|---|---|---|
| 10:52:07 | open, cold, saved position | `document_cache_hit=false`, model 7200ms, fp reused=false |
| 10:52:14 | layout check | reject, saved style 0 / sheet 265054395 |
| 10:52:15 | chapter-count | ready=true, 41 chapters, **142ms**, cache_hit=false |
| 10:52:27 | close save | saved=true, 1ms |

Control: the EPUB retained reopen (10:47:25) returns counts instantly
(ready=true, cache_hit=true, 3.9ms) — the whole-book path serves cached
counts; only the FB2 slice path does not.

## (P1) Retained reopen drops `full_`

### Mechanism (proven)

1. Build #1 finishes at 10:43:52; close #1 (10:44:03) saves through
   `full_->saveDocumentCache()`, which is reachable only when
   `fullDocumentReady()` is true. So `full_` is ready at 10:44:03.
2. Opens 2–4 (same retained `EngineDocument`, `retained_book_hit=true`)
   report `chapter-count ready=false` in ~10ms. The 10ms is
   `captureChapters` alone (render-end shows `chapters_ms` ≈ 9–10ms);
   `wordCounts` itself returns instantly, i.e. the slice-path
   early-out `if (!fullDocumentReady()) return {};` — not a failed
   count (a count takes ≥3ms even on hit, 100ms+ on recount).
3. Builds #2/#3 (`full-document-ready from_cache=true`) prove `full_`
   was null/stale when they started: `prepareFullDocument` returns
   `Ready` without rebuilding while `full_` is ready
   (`reader_source.cpp`, `if (full_) return FullDocument::Ready`).

So a ready `full_` is discarded on every close→reopen transition, and
each reopen restarts the background build (which hits the disk cache
but finishes seconds after the open). The session ends with the prefix
still shown (`state.json`: `book_fraction=0.012`, `continues_after=true`)
and the footer on `Расчёт…`.

### The only in-session resetter

`full_` is reset in-session only by `prepareFullDocument`
(`reader_source.cpp`):

```cpp
if (full_ && (key != fullKey_ || size_ != fullSize_))
    full_.reset();
```

ruled out: `removeDocumentCache` (no evict event),
EPUB window crossing (`*this = move(*next)`, FB2 has no windows),
`setChapterMode` adopt-consume (FB2 never calls it —
`windowFirst_ < 0` is forced), build-finish overwrite (only assigns).
The reset therefore runs in an early-idle `prepareFullDocument` round
after each reopen, because `fullDocumentKey(settingsState())` or
`size_` no longer matches the build-time key.

### The flipper (not yet identified — instrumentation needed)

Every key input was audited stable across a retained reopen with
unchanged settings: all `settingsState()` members (assigned only in
`configure` or with same-values in `updateAppearance`), `size_`
(same viewport, `auto_rotate` off, no `setting-changed` events),
`slicePages_` (set once at open), `layoutFontDigest` (process-cached),
`documentCachePolicy` (cached, same inputs), `dom_version` (member,
`20260812` everywhere). No mutator exists in `retained()` tail,
`releaseRetired`/`releaseImages`, `publishCover`, `restoreSavedPosition`,
`capture`, or the no-change `updateAppearance` path.

Remaining suspects, in order:

1. **Non-idempotent normalization in `updateAppearance`.**
   `opticalSize = normalizedOpticalSize(optical, requestedOptical)`
   and the `face_`/`axisWeight_`/`columnSpacing` recomputes assume
   round-trip stability (`saved → live → saved → live == live`).
   If any normalization is not idempotent, every retained open flips
   one member and the key. Needs a per-field diff log.
2. **`job.size` vs `fullSize_`.** `readingViewport()` is deterministic
   per (screen, prefs), but any chrome-driven viewport difference
   between close and reopen flips `size_ != fullSize_`. Needs the two
   sizes logged at `openRetained`.
3. **Unknown-unknown.** A member mutated off the reviewed paths.
   Needs `fullKey_` vs live key (plus full `settingsState()` diff)
   logged at every `openRetained` and every `prepareFullDocument`
   reset.

Decisive next step: a diagnostics-only patch that logs, at each
retained open and each reset, `fullKey_`, the live
`fullDocumentKey(settingsState())`, `fullSize_` vs `size_`, and the
per-field diff. One device run pinpoints the flipper.

### Fix direction once confirmed

- Make the flipping normalization idempotent / the size stable so a
  benign reopen keeps `full_` (root fix).
- Additionally, give the slice path the window path's memory:
  `reader_word_counts.cpp` already serves previously published
  `totalWords_`/`graph_` for spine windows; the slice path checks
  `fullDocumentReady()` first and never consults its own published
  counts. (Word counts are layout-independent, so cached words are
  always safe; page fields still need `full_`, so this alone does not
  clear `Расчёт…` but it fixes word-dependent fields.)

## (P2) Post-reboot parsed-cache miss

### The paradox

The cache filename is `translit(fp)`.`crc32`.`flags`.cr3 with
`crc32 = documentCacheChecksum(policy + domVersion + formatVersion)`.
Audit of every input across the 10:51:04 reboot (same book, same app,
no `setting-changed` events, both states show `bold_reading=off`,
`dom_version=20260812`):

| input | value | stable? |
|---|---|---|
| fingerprint (name) | content SHA, hashed fresh 10:52:07 (`reused=false`) | yes |
| `KOBALT_LAYOUT_POLICY` + css/leading/line-height + ppi | constants | yes |
| `fb2::cachePolicy` | `:fb2-v10:` | yes |
| `:external-binary-v1` | always on for FB2 | yes |
| bionic/comics/user-CSS | off/false/unchanged | yes |
| `domVersion_` | `20260812 == gDOMVersionCurrent` both with and without position | yes |
| `formatVersion` | 21 | yes |
| persistence flags | preformatted absent (in-session hits prove lookup/save agree) | yes |
| directory | same `.cache` (build copies it) | yes |

The name is therefore identical — yet 10:44:37/10:45:01 read
`sheet=265054875` (good, written 10:44:03) while 10:52:07 reads
`style=0/sheet=265054395` (stale/old-format header) under that name,
with no content writer in between (only 1ms no-op saves and one
rejected save). A same-name content revert without a writer is
impossible, so one premise must be wrong. Resolution requires the
device's `.cache` directory: file names (exact `crc.flags`), sizes,
mtimes, and each file's stored `REND_PARAMS` header.

### Surviving hypotheses (ranked)

1. **Two same-prefix files (name flip via an unverified input).**
   Something in `(fname, crc, flags)` differs between the background
   builds that hit and the main opens that miss. All inputs above
   were verified except by direct filename comparison. A listing
   decides this immediately.
2. **Stale-format header in a current-named file.** `saved_style=0`
   with nonzero sheet/flags/dims looks like an old-format
   `REND_PARAMS` block. If deserialization tolerates it, an ancient
   file under a colliding current name would read exactly like this.
   Same listing decides it.
3. **Index/desync or `.keep` shadowing.** `openExisting` tries
   `name + ".keep"` first, before the index; a user-added or
   bug-created `.keep` with ancient content would shadow the good
   file on every open. No code path creates `.keep` from nothing,
   so this needs the listing too.
4. **Free-space red herring (ruled out).** `DocumentCacheScope`
   disables below 256MiB, and `free_kib` reads 22–52MiB — but the
   large book hits the cache in the same window, so the `.cache`
   filesystem itself is fine; `free_kib` is system-wide.

Killed along the way (kept here so nobody retries them):
`domVersion` main-vs-build split (default equals current, both are
`20260812`); `:external-binary-v1` flip (always set for FB2);
persistence-flags flip (in-session hits prove lookup/save agree);
prefix engine truncating the file (fresh parse never creates it;
prefix saves are rejected); rename/move confusion
(`renameExisting` is a no-op under exact lookup);
`stylesheetHash` non-determinism (current side is `265054875` in
both processes).

### Latent bug found while auditing (flagged, not yet triggered)

`domVersion_ = position.isEmpty() ? gDOMVersionCurrent
: saved.dom_version`. Today the default equals current, so main and
background build agree. After any future `DOM_VERSION_CURRENT` bump,
mains opening books with old saved positions would use the old
version while position-stripped background builds use the new one —
a permanent main/build cache split-brain for every sliced book.
Worth a proactive fix (pass the main's `domVersion_` to the build
instead of re-deriving it).

## Display verdict

No counter-display bug. `chromeValues` sets `percentTenths >= 0`
exactly while `book_fraction` is present without rough counts, and
`chapterPagesPending` exactly while chapter paging is pending —
both correctly describe "prefix shown, whole book not adopted".
`header_footer::content` renders `Расчёт…` exactly in those states.
The counters are honest; the open logic starves them.

## Incidental finding (perf, not the recount)

`updateAppearance` (`engine_document.cpp`) computes

```cpp
const bool styled = comicsChanged || normalizeTextColors != comicsChanged
        || normalizeTextColors_ || ...
```

The trailing `normalizeTextColors_` is a bare live member, not a
comparison (and `normalizeTextColors != comicsChanged` compares a
value against a changed-flag). On this device
`normalize_text_colors=true`, so `styled` is true on **every**
`applyAppearance`, forcing a wasted restyle on every retained open.
Members keep same values, so the key is unaffected — perf only.
Recommend `normalizeTextColors != normalizeTextColors_`.

## Recommendations

1. **(P1)** Diagnostics-only patch: log `fullKey_` vs live
   `fullDocumentKey(settingsState())`, `fullSize_` vs `size_`, and the
   per-field `settingsState()` diff at every `openRetained` and every
   `prepareFullDocument` reset. One device run identifies the flipper;
   then fix it at the source (normalization idempotency / size
   stability).
2. **(P2)** Device `.cache` dump (names, sizes, mtimes, stored
   `REND_PARAMS` per file, plus any `.keep`). The hypothesis ranking
   above collapses to one as soon as the listing exists.
3. **(P2-latent)** Pass the main's `domVersion_` into the background
   build instead of re-deriving it from position-stripped settings,
   before the next `DOM_VERSION_CURRENT` bump makes it live.
4. **Incidental** Fix the `styled` disjunction (`normalizeTextColors
   != normalizeTextColors_`).
5. No counter-display changes needed.

## Update from the bf8eddc log (P2 goes in-process)

The 059h device run (log 39e3dc9) reproduced the parsed-cache miss
without any reboot: the large book saved its parsed cache at 20:30:17
(`saved=true`, 144ms) and missed it at 20:31:06 (stale sentinel,
22s re-parse) while the fingerprint gate itself HIT in 4ms. No evict,
no cr3 prune, same boot. The reboot/mount family of P2 hypotheses is
dead for the parsed cache; the mechanism is in-process. Two candidates
survive: (a) shared-index clobber — the small book's save rewrites
`cr3cache.inx` without the large entry, and the next open's
`removeExtraFiles` deletes the now-unindexed large `.cr3` (the 8be07b3
dump's single-entry index supports this); (b) save/lookup name flip via
`domVersion` (position-stripped build saves under CURRENT, the main
open looks up under `saved.dom_version`) — the flagged latent bug may
be live. Discriminator: a mid-check `.cache` dump (names, index
entries, headers) without clearing.

Separately, the same run FAILED 059g's boot-stable promise: the gate
missed across a proven reboot (full 11.3s rehash) while parsed cache,
index and counts all hit. Prime suspect is stable-field drift
(mtime/ctime) across the FAT-family mount; see the
[059h verdict](beta11-fb2-device-bf8eddc.md) for the ranked hypotheses
and the no-open-dump + miss-instrument plan.
## Update from the run115 dumps (P2 resolved, drift confirmed)

run115 (dumps `7fe3e4d`, runtime bf8eddc on both boots) closed both open
questions without a new build; see the
[run115 verdict](beta11-run115-device-verdict.md).

(P2) RESOLVED as clobber + purge, name flip falsified: after opening the
small book the large `.cr3` is gone (the engine purges the unindexed
file) and `cr3cache.inx` holds a single entry naming the small book. The
B5 reopen runs 25.6 s with gate hit (0 ms) and index hit (86 ms) — a pure
parsed miss with full layer separation. The latent `domVersion`
save/lookup flip is dead as the P2 mechanism (the file is absent, not
orphaned). Parsed single-slot (one `.cr3` + one-entry index) is an
engine-level limitation, separate future work.

Gate drift CONFIRMED with an exact quantum: the large-book slot stepped
-10800 s on mtime AND ctime across reboot 1 (size/fingerprint unchanged,
Oct-2024 stamps — the file untouched), then stayed stable across
reboot 2 (13 ms hit). ctime shifting too proves wall-clock
(VFAT-family) timestamps under `/mnt/onboard`; the coherent mtime shift
of the `.cache` files themselves fits a sys_tz UTC to MSK step. Deletion
is excluded (slot present and valid in all 8 dumps, zero eviction events
in phase A). Both manual A5 opens were fast because they followed the
startup book-preload (~8 s after boot, 0 input events), which caught the
15.9 s miss — both DUMP-2 captures are post-preload, so a pristine
post-reboot dump is unobservable while the preload lives. run114 step 3
was the same phenomenon.

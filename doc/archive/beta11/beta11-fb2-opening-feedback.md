# Slow-inspection feedback: read/hash split, hash progress, loader caption (059d)

## Observation

Device log4316077 warms the 203MiB original in ~14-17s, of which ~11-12s is
one silent worker hash (`opening-phases directory_ms`, no progress between
`open-start` and `Content 100`). The loading bar maps the Content stage to
0-3% and the hint says "Preparing…" (then "This may take a while"), so the
loader looks frozen for the whole check. Triage could not tell whether the
11s is storage or CPU.

## Remedy

Layer059d, no cache/schema/routing/behavior change:

- (c) `Publication` times the FB2 content hash as read vs hash milliseconds
  (`QElapsedTimer` around `read`/`addData`; ~50ns overhead per 64KiB chunk)
  and exposes the split. `opening-phases` gains `directory_read_ms` and
  `directory_hash_ms` (zero for archives). One device open now decides the
  next step: I/O-bound means only latency hiding can help; CPU-bound means
  the SHA path itself is the target.
- (b1) The hash loop reports its hashed fraction through a new optional
  `Publication::inspect` callback (defaulted; every other caller is
  untouched). `OpeningJob` maps it to `OpeningStage::Content` reports over
  the existing worker-to-GUI marshalled progress path, throttled for e-ink
  as before. The Content bar window is unchanged.
- (b2) The loader names the check once: `ReaderOpeningView::setStageText`
  drives the existing hint label (uppercase, as today), called by the Kobo
  coordinator on the first Content report. Later stages keep "Preparing…",
  the 4s slow-open reassurance and the fallback/reopening texts win as
  before, repeats never repaint. New caption `opening.verifying`:
  "Verifying your book" / "Проверка книги" (wording approved 2026-12-05,
  scope Content-only).

## Tests

`model.local-resources` (runs in beta11 CI) asserts the progress sequence
ends at 100 without moving backwards, the split is present, and a failed
inspection clears it. The desktop `loadingScreens` check asserts the caption
reaches the hint uppercased and empty text keeps it; it adds no captures, so
the gallery is unchanged. UI coverage runs in the full suite, not beta11 CI.

## Validation

Scoped CI47548803875 (run109, 9e84d08) all-4 PASS. Device check FAILED on all
three goals; root causes traced to 059d's own code, not to cache/schema/routing:
see [device triage](beta11-fb2-device-9e84d08.md). In short: (c) `restart()`
returns milliseconds but the split divides by 1e6, so read/hash are always 0
(the host test only asserted >= 0); (b2) the caption is dropped three times —
`!hint` race on the deferred path (4x `opening-controls-late`), the 4s `delayed`
latch, and the timer overwrite with MAY_TAKE_A_WHILE (exactly the screenshot
text), while the desktop test covered prepared controls without the timer. (b1)
verdict revised: `opening-stage` logs only stage changes and 100% by pre-existing
design, and STAGE 0 100 in all four GUI opens proves worker-to-GUI delivery
works — intermediates reached `setProgress` but stay invisible inside the frozen
0-3% Content window. No reduced-book substitute; host timings remain
non-evidence. Layer 059e restores the standard loader (caption and Content
callback removed) and fixes the split units; see
[059e](beta11-fb2-opening-standard.md).

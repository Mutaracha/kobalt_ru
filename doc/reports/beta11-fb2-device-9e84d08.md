# Device triage of the 059d feedback layer (log 4a9c87f, runtime 9e84d08)

## Source

`external/reports/9e84d08/diagnostics.zip`, 88709 bytes, `testzip` clean:
3162 events plus session-context/session/state. Runtime 9e84d08 (059d),
source_modified=false, v1.0-beta.11, RU locale. Book
`Cat_Cat - Техногенные катастрофы I.fb2` (raw single-file FB2). Reboot at
18:04:00Z splits the log; user screenshots show only `ПОДГОТОВКА КНИГИ` /
`ЭТО МОЖЕТ ЗАНЯТЬ НЕКОТОРОЕ ВРЕМЯ`, never `ПРОВЕРКА КНИГИ`.

## Opens: 4 GUI + 1 headless preload

| open (UTC) | kind | elapsed | directory | read | hash | STAGE |
|---|---|---|---|---|---|---|
| 18:02:39 | GUI | 11741ms | 11401ms | 0 | 0 | 0 100 / 1 0 / 4 0+100 |
| 18:03:02 | GUI | 11621ms | 11284ms | 0 | 0 | 0 100 / 1 0 / 4 0+100 |
| 18:04:08 | headless preload warmup | 15508ms | 12315ms | 0 | 0 | none |
| 18:05:38 | GUI | 13217ms | 12881ms | 0 | 0 | 0 100 / 1 0 / 4 0+100 |
| 18:05:59 | GUI | 11689ms | 11330ms | 0 | 0 | 0 100 / 1 0 / 4 0+100 |

The 18:04:08 open carries no `opening-stage` and no `opening-step` events and
a fresh `boot_ms`: it is the separated-preload worker warming the book after
the reboot, not a fifth user open and not a double count. All four GUI opens
took the deferred-controls path (4x `opening-controls-late`). BINIDX stayed
84-118ms reused+skipped throughout: no re-hash regression, the ~11-13s is the
one remaining full content hash by design.

## (c) read/hash split is zero: unit bug in 059d

`Publication::inspectFb2` (raw-FB2 branch) accumulates
`QElapsedTimer::restart()` into `readNs`/`hashNs` and divides by 1e6 — but
`restart()` returns **milliseconds**. 12s becomes `12000/1e6 = 0` for every
realistic open; the timers ran, the units killed the values. The same
`Publication` instance feeds `opening-phases`, so this single bug explains
all five zero splits. CI was blind: the host test asserted only `split >= 0`,
which zero satisfies. Fix direction: accumulate milliseconds and assign
directly; regress with a multi-MB in-memory inspect asserting
`read + hash > 0` (SHA-256 cannot finish that in 0ms, so the test is not
flaky). The I/O-vs-CPU decision for (c) stays open until a fixed build logs
nonzero splits.

## (b2) caption missing: dropped three times, all outside CI coverage

`setStageText` (`opening.cpp`) refuses the caption when `!hint`, `fallback`,
`delayed`, empty, or repeated — and on this device every layer fired:

1. **Race.** The coordinator sends the caption synchronously at open start,
   before `prepareControls` builds `hint` on the deferred path (`!hint` ->
   drop). The one-shot `openingCaption` latch then blocks any retry, and the
   late-controls lambda re-sends only `setProgress`, never the caption.
2. **Latch.** At 4s the hint timer sets `delayed = true`, permanently
   refusing `setStageText` for the remaining ~8s of the check.
3. **Overwrite.** The same timer unconditionally replaces the hint with
   MAY_TAKE_A_WHILE — exactly the screenshot text, proving it fired.

The desktop test covered prepared controls with the timer unfired, so CI
stayed green. Fix direction (dialog-internal, no interface change): stash a
pending caption when `hint` is missing and apply it in `prepareControls`;
make the 4s timer keep an active stage caption instead of clobbering it.
Regress with a deferred-controls test plus timer retention.

## (b1) verdict revised: the log channel cannot carry intermediates

`updateOpening` logs `opening-stage` only on stage change or 100% — a
pre-existing design, not a 059d regression. "No intermediate Content percent
in the log" was therefore a misread: the log is silent by construction, not
because callbacks failed. `STAGE 0 100` in all four GUI opens proves the
worker-to-GUI-to-dialog delivery path works end to end; intermediates took
the same path into `setProgress` under the 200ms e-ink throttle. Visible
motion was still impossible: Content maps to the frozen 0-3% bar window.
Acceptance for Content feedback is the caption (b2), which is why 059d added
it; no window change is proposed.

## Next

059e code (ms units, surviving caption, two regression tests) is designed and
scoped but explicitly deferred: docs-only by user decision, implementation on
a separate order. Scope stays frozen (Content 0-3% window, verifying wording
Content-only). Small-book smoke and the acceptance checklist wait for a fixed
build; no reduced-book substitute.

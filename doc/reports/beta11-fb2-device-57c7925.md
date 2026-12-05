# Device check of the 059e standard loader (log 3389637, runtime 57c7925)

## Source

`external/reports/57c7925/diagnostics.zip`, 67887 bytes, `testzip` clean:
2353 events plus session-context/session/state. Runtime 57c7925 (059e fix
revision), build Dec 5 2026 19:00:08, v1.0-beta.11, RU locale. Book
`Cat_Cat - Техногенные катастрофы I.fb2`, same as the 059d log. Fresh boot
at 19:16:41, no mid-session reboot.

## Session and splits

One headless separated-preload warmup plus two GUI opens, all the large book:

| open (UTC) | kind | elapsed | directory | read | hash | read+hash vs dir |
|---|---|---|---|---|---|---|
| 19:16:51 | preload | 13612ms | 12366ms | 1028ms | 11298ms | -40ms |
| 19:17:33 | GUI | 11638ms | 11302ms | 365ms | 10909ms | -28ms |
| 19:20:31 | GUI | 11617ms | 11248ms | 325ms | 10896ms | -27ms |

Both GUI opens took the deferred-controls path (2x `opening-controls-late`)
and reached `reading`; both closes are clean. `book-preload-end`
ready=true/13616ms: the first separated-preload observation on a post-059b
runtime, closing the 059b-runtime preload pending item on the newer runtime.

The split works end to end: read falls 1028 -> 325ms as the page cache warms
while hash stays ~10.9-11.3s, and the sum lands 27-40ms below `directory_ms`
— exactly the untimed head read, file identity and hex encoding predicted in
the handoff. Millisecond units with nanosecond accumulation are validated on
device. Verdict: **CPU-bound at ~97%** — the SHA path itself is the target;
only latency hiding could help the read side, and there is almost nothing to
hide (~3%).

## Checklist results (from the run110 handoff)

1. Nonzero sane split: PASS (table above).
2. I/O vs CPU verdict: CPU-bound, recorded above; no optimization started.
3. Standard loader: PASS by build content (caption strings and callback
   removed, CI green); no loader screenshots in this upload to reconfirm
   pixels.
4. No re-hash regression: PASS — `fb2-binary-index` success with
   `verification_skipped=true` on all three opens, totals ~11.6-13.6s.
5. Small-book smoke: NOT COVERED — all three opens are the ~11s large book;
   stays open.
6. No new diagnostics: PASS with notes — `nickel-recent-book` warning x2 and
   `native-export-end` failed x2 (`error.position_has_no_source_chapter`) are
   the known Nickel-export quirk family at close checkpoints;
   `main-thread-wait` warnings x4 are 50-100ms Nickel-bridge waits
   (`nickel-progress-write`, `nickel-opening-status`). Nothing new.

## Next

Small-book smoke still needs a log with small opens. Turns/TOC/cancel stay
open. The CPU verdict points the next layer at the SHA path (or hiding the
check's latency); that scope decision is not taken here.

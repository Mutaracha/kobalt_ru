# B11-LARGE-FB2: device diagnostic review3460536

## Scope and provenance

User reports that the original book opens, displays its embedded cover and counts
pages in the background, but the second opening is even slower. This accepts
**opening/cover/background count observed**, not complete image/navigation/cancel
or safe-memory acceptance.

Inputs: commit34605363ef9c8c2bacecb47cff06e7fb21b5319a,
`external/reports/6159b5e7/diagnostics.zip`, plus contemporaneous `sleep-3.log`
(saved alongside the ZIP). No original bytes changed. The ZIP contains multiple
older sessions/process starts; do not aggregate it as one run. Relevant startup:
21:10:00.460Z, pid214, unmodified6159b5e707ff61ae155082ea9d570b04ee369ded,
Qt5.2.1/firmware4.38.23852. JSON timestamps are UTC; sleep-3 uses UTC+3.
The attached crash and December2 errors are reviewed **separately** in
[historical crash review](beta11-separate-crashes-3460536.md).

## Measured opening phases

Two `session/status=reading` events are the authoritative timing snapshots:
21:22:18.187Z and21:25:07.706Z. The first loading UI appears at21:21:08.634Z;
the second at21:23:37.681Z. `total_ms` starts slightly before that loading event.

| Recorded metric | First | Second |
|---|---:|---:|
| total_ms | 70312 | 91137 |
| prepare_ms | 12832 | 11374 |
| load_and_layout_ms | 55536 | 78099 |
| opening-phases directory_ms | 11262 | 11174 |
| ResourceCache load_ms | 38321.785 | 37983.853 |
| model_parse_ms | 198 | 208 |
| model_paginate_ms | 2570 | 28389 |
| model_cache_hit / retained_book_hit | false / false | false / false |
| fb2_startup_slice | true | false |
| saved_position | false | true |
| transferred/allocated XML bytes | 501999 | 501999 |

The user-observed slowdown is confirmed: +20825ms (~30%). First opening renders
a Hybrid prefix (49 loaded pages in subsequent worker events), then the full
book is built in the background:21:22:32.695–21:22:59.836Z (~27.14s, including its
recorded worker interval). Second opening has a saved position, deliberately
skips the startup prefix and spends28.389s paginating the full document before
showing the reading frame. Final state:432 pages,55 chapters, page3 at the first
section's title. Host1728 pages used a different viewport/settings; this is not
by itself a pagination regression.

Most startup cost precedes pagination: ~38s resource projection/index work and
~11s worker inspection, plus the prepare phase. Source review confirms full raw
FB2 inspection both in plainPublication/openLocalPublication and OpeningJob,
then BinaryIndex scan/base64 validation. Do not equate model_parse_ms (~0.2s)
with the cost of reading/validating the203MiB original. ResourceCache load timing
covers provider work, not pure disk I/O or pure XML parsing. A smaller Hybrid
fragment cannot eliminate those pre-layout passes.

## Cache failure and concrete lifecycle mismatch

`document-cache-save` reports saved=false at21:23:15.475Z (3ms) and21:25:19.801Z
(4ms). Both opens report cache misses. This is not a successful warm reopen and
must not be described as merely slower cache loading.

Source at6159b5e7 exposes an integration mismatch:
1. ReaderSession::retained (reader_session.cpp837ff) calls cancelSource before
   queuing releaseImages/saveDocumentCache on the worker.
2. cancelSource cancels the SourceLease (line935).
3. BinaryDocument::valid treats a cancelled lease as permanently invalid, clears
   decoded data and closes the descriptor.
4. EngineDocument::resourceError calls that valid() method. saveDocumentCache's
   guard rejects a nonempty resource error before writing. For a prefix it first
   delegates to its prepared full document, sharing the same source access.
5. Live separated EngineDocument rebind is also deliberately refused, so retained
   DOM reuse is not a replacement for the missing parsed-cache save.

This is a deterministic problematic call ordering in the implementation, consistent
with the two fast saved=false events. The logs do not record the precise save
rejection branch, so other cache prerequisites (path/free space/migration) are
not independently excluded. The prior native cache test saved with an **active**
lease; it did not exercise ReaderSession's close/cancel/save sequence. Its PASS
was insufficient evidence for the device lifecycle.

Next implementation work: reproduce that exact session sequence, distinguish
normal close from revoked/changed sources, and allow a safe already-built cache
checkpoint without resurrecting read permission or serializing a partial/invalid
source. Keep cancel/revocation permanent for binary streams; do not solve this
by extending the lease indefinitely or skipping fingerprint validation. Add an
explicit diagnostic rejection reason. Then assess authorized index reuse and
remove redundant scans without accepting a changed source. No runtime fix is
included in this review. Follow-up layer056 and its native/Qt5 verification are
recorded in [close checkpoint](beta11-fb2-close-checkpoint.md); device repeat
remains pending.

## Memory and sleep: not the historical crash

At first reading event: RSS168408KiB, peak177372KiB; second: RSS188084KiB,
process peak200900KiB (~196.2MiB), MemAvailable286604KiB. Relevant interval has
96 resource-bearing events, maximum sampled RSS200684KiB, no memory_pressure=true;
FD count47/48 against soft limit1024. The peak includes Nickel and prior process
activity; it is not a measured standalone Kobalt allocation or a proven leak.
This device evidence supersedes using host73.4MiB as a target memory estimate,
but is not an exhaustive memory-safety guarantee.

For both opening intervals, BOOTTIME minus MONOTONIC stays constant (about197850ms
first,221109ms second). No completed suspend inside either actual loading interval
explains the70/91s. A power write finishing21:21:07.137Z precedes the first opening;
another finishing21:23:37.121Z precedes the second. Sleep/standby activity does
exist during the intervening reading period (e.g.21:22:23–26 and21:23:05–12).
Do not collapse those events into the loading duration or infer manual/automatic
initiator solely from canSuspend/caller chains. Saved disable_reader_standby=false;
no new sleep fix or proven attribution to another plugin follows from this test.

## Validation and next state

Review only: ZIP/JSON parsing, timestamp/phase comparison and exact6159b5e7 source
trace. No new native build, package or device fix. Keep accepted footnotes/sleep
scope closed. Priorities: close/cache lifecycle regression first, then retained
index/inspection cost, then device repeat measurement. Full original image/TOC
navigation, exact reopen position and cancellation acceptance remain unrecorded.

# Device handoff: run110 (059e, standard loader, millisecond split)

## Build

Runtime commit `57c7925`, scoped CI47556562943 all-4 PASS. Standard loader
restored (059d caption and Content callback removed); the only 059d remnant
is the read/hash split instrumentation, fixed to milliseconds with
nanosecond accumulation ([mechanism](beta11-fb2-opening-standard.md)).

| artifact | id | bytes | use |
|---|---|---|---|
| `Kobalt-ru-beta11-reader-library-qt5` | 15947239530 | 6977841 | primary download: overlay when Bootstrap is compatible |
| `Kobalt-ru-beta11-candidate-qt5-UNVERIFIED` | 15948595128 | 48467717 | full package only if the overlay does not apply |
| `beta11-migration-audit-NOT-INSTALLABLE` | 15947858121 | 422459 | audit, not installable |

Sandbox note: artifact blobs live outside the sandbox allowlist, so the
payload could not be downloaded here — only API presence/size/expiry was
verified (all present, none expired). Install from the GitHub run page.

## Suggested session

Same large book as before (`Cat_Cat - Техногенные катастрофы I.fb2`), RU
locale, fresh boot preferred so the log holds GUI opens without a mid-session
reboot. Then one small FB2 and one small EPUB for smoke.

## Acceptance checks

1. **Split is nonzero and sane.** Every large-book `opening-phases`:
   `directory_read_ms + directory_hash_ms > 0`, both `>= 0`, and the sum
   close to but slightly below `directory_ms` (the 64KiB head read, file
   identity and hex encoding sit outside the timed loop). Zeros here mean
   the fix did not reach the device build.
2. **I/O vs CPU verdict.** The split ratio decides the next step: read-bound
   means only latency hiding can help; hash-bound means the SHA path itself
   is the target. Record the numbers, do not optimize yet.
3. **Standard loader visible.** `ПОДГОТОВКА КНИГИ`, then after 4s
   `ЭТО МОЖЕТ ЗАНЯТЬ НЕКОТОРОЕ ВРЕМЯ`; no verifying caption (removed by
   design); the bar follows the standard stage mapping.
4. **No re-hash regression.** BINIDX stays ~100ms reused+skipped as in the
   9e84d08 log; totals stay ~12-15s (one full content hash by design).
5. **Small-book smoke.** Small FB2 and EPUB open normally, first frame
   timely, no errors. Page turns, TOC jumps and cancel stay open items and
   are not required here.
6. **No new diagnostics.** No error/severity records beyond the known
   Nickel-export quirks (recent-book warning, native-export-end
   failed/unknown at close checkpoints).

## Evidence to upload

`external/reports/57c7925/diagnostics.zip` (bytes preserved, upload-only
commit runs no CI), plus a note of what was opened and when. No
reduced/reencoded substitute for the large book.

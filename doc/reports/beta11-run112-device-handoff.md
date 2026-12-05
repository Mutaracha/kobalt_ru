# Device handoff: run112 (059f, identity gate, About credit)

## Build

Runtime commit `b46a8fd`, scoped CI47561901221 all-4 PASS (first revision
`cda5d31` failed to compile on an extra brace in the gated inspect call,
run111). Raw-FB2 inspection reuses the fingerprint when a checksummed record
proves this exact file generation was hashed before, and fails closed to a
full hash on any doubt ([mechanism](beta11-fb2-identity-gate.md)). The About
screen carries the agreed credit "Сделано с ♥ Nico Verbruggen".

| artifact | id | bytes | use |
|---|---|---|---|
| `Kobalt-ru-beta11-reader-library-qt5` | 15950721502 | 6978025 | primary download: overlay when Bootstrap is compatible |
| `Kobalt-ru-beta11-candidate-qt5-UNVERIFIED` | 15950137637 | 48468131 | full package only if the overlay does not apply |
| `beta11-migration-audit-NOT-INSTALLABLE` | 15949724996 | 422459 | audit, not installable |

Sandbox note: artifact blobs live outside the sandbox allowlist, so only
API presence/size/expiry was verified (all present, none expired). Install
from the GitHub run page.

## Suggested session

Same large book as before (`Cat_Cat - Техногенные катастрофы I.fb2`), RU
locale, fresh boot preferred. Open it twice (gate cold, then warm), then one
small FB2 and one small EPUB for the still-open smoke item.

## Acceptance checks

1. **Gate cold, then warm.** First large-book `opening-phases` after install:
   `fingerprint_reused=false`, `directory_ms` ~11-13s (one full hash, warms
   the record). Second open of the unchanged book: `fingerprint_reused=true`,
   `directory_ms` small (tens of ms), `directory_read_ms`/`directory_hash_ms`
   zero, `STAGE 0 100` within a second of `open-start`. Total open should
   drop from ~12s toward ~1s.
2. **Edit re-hashes.** If the session allows: modify the book (any byte) and
   reopen — expect `fingerprint_reused=false` with a full-length directory
   time. Do not ship the modified file as evidence; the unmodified original
   stays the reference book.
3. **About credit.** The About screen shows "Сделано с ♥ Nico Verbruggen"
   (one screenshot suffices).
4. **No re-hash regression.** `fb2-binary-index` success with
   `verification_skipped=true` on warm opens; no new error/severity records
   beyond the known Nickel-export quirk family.
5. **Small-book smoke (still open).** Small FB2 and EPUB open normally with
   timely first frames; record what was opened and when.

## Evidence to upload

`external/reports/b46a8fd/diagnostics.zip` (bytes preserved, upload-only
commit runs no CI), plus the open/edit sequence and the About screenshot. No
reduced/reencoded substitute for the large book.

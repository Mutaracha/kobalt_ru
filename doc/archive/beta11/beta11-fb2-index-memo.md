# Separated FB2 index reuse candidate

**Superseded by layer058.** This same-process mechanism does not cover the user’s
normal book-close/Kobalt-close lifecycle. Its static memo is removed by
[persistent index work](beta11-fb2-persistent-index.md). Packages below are
historical evidence, not the recommended next device test.

## Implementation and limits

Layer057 targets repeated37.7s binary index construction observed in device
03ed6e6. One process-local metadata memo retains only the last successfully
validated BinaryIndex (structure, resource offsets/types/sizes/SHA), with a2MiB
accounting budget. It never retains a lease, live BinaryDocument, descriptor or
decoded images. Oversized successful metadata clears the memo. Cold opening or
process/library restart still constructs the index; switching books replaces it.

On each new BinaryDocument, open a new file under the supplied live lease, obtain
the descriptor/path identity, select a metadata candidate by length/fingerprint,
then **rehash every byte of that new file** before reuse. Verify cancellation
throughout and identity after verification. A caller fingerprint or stat alone
never authorizes reuse. Failed verification fails closed without reparsing under
an old key. New source access/decoded cache remains independent of old cancelled
or revoked streams. Existing source identity checks on lazy reads/checkpoints
stay in place. The existing stat guard is not claimed to be a snapshot guarantee.

This replaces repeated base64 syntax/decode/hash plus XML/index reconstruction
with full-file SHA checking on a warm metadata hit. It does NOT eliminate all
full IO scans, the GUI/worker Publication inspections, or the cold binary decode.
No expected device latency is quoted until measured. Persistent index storage
would need a separate bounded serialization/corruption/identity design; this
candidate intentionally adds no sidecar/schema/cache-version/data migration.
EPUB/fonts/rendering/UI remain unchanged.

New diagnostic: fb2-binary-index success, metadata_reused, elapsed_ms. In a
same-process normal close/reopen, expect metadata_reused=true on reopening; after
process/library restart false is correct. Model-cache hit and binary metadata hit
are independent.

## Validation

Local SHA/export11-layer source/test parity PASS; beta11 tooling19 and script6
unit tests PASS. No local Qt/CMake/Docker SDK. Native/Qt5 CI PASS; details below.

The existing focused CI includes added binary-index regressions: cold/warm exact
structure and lazy bytes, old cancelled access denied, explicit revoke denied,
interrupted warm full-byte verification, same-length mutation with stale key
rejected, changed fingerprint rebuilds, one-entry replacement, metadata over2MiB
not memoized. Existing original fixture opt-in now measures cold/warm document
index construction and requires identical original structure/IDs and a warm lazy
read. Existing real session close/cache regressions remain enabled.

Device follow-up pending: same original, one uninterrupted open/close/reopen in
the same process; compare fb2-binary-index timing and total, exact position,
cover/images/TOC, plus cancel/new session. Do not reduce/reencode the book.

## Verified build and device handoff

Runtimebd2c02bda9b25548e413c12c118d6be8c2e0fabe, build100098:
[CI47440203511](https://github.com/Mutaracha/kobalt_ru/actions/runs/47440203511)
all four jobs PASS (safety audit, updater safety, focused Linux, Kobo Qt5).
Linux runs the added memo/cancellation/mutation/budget assertions and original
cold/warm equality/reuse/lazy-read assertions, plus the existing session/cache,
reader lifecycle and focused compatibility checks. This is not the full desktop
suite or physical-device acceptance.

Original Linux opening probe:1728 pages,55 chapters,1179ms inspect,11189ms total,
peak76124KiB. It is a cold reader opening, not a device warm-opening speed claim.
The standalone test prints ORIGINAL_INDEX cold/warm timings, but raw CI log download
failed with EOF in this environment; those numeric timings were not retrieved and
are not reported. Successful test status and the original-index check annotation
are available through GitHub checks. No device speedup is established yet.

Primary package for compatible installed Bootstrap/resources:
[small reader-library overlay, 6,967,553 bytes](https://github.com/Mutaracha/kobalt_ru/actions/runs/47440203511/artifacts/15896997171).
Bootstrap/resources/font/UI payload unchanged. Initial install or incompatible
Bootstrap/resources only:
[full candidate, 48,457,318 bytes](https://github.com/Mutaracha/kobalt_ru/actions/runs/47440203511/artifacts/15898586636).
Use the existing profile backup/schema contract; no storage migration is added.

Retest the original without process restart between first open and close/reopen.
Keep both fb2-binary-index diagnostic entries: first may be cold, second should
be metadata_reused=true. Record total and elapsed_ms, confirm model-cache hit,
cover, exact position and navigation. A false metadata_reused after process/library
restart is expected; this candidate does not accelerate across restarts.

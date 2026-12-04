# Separated FB2: checkpoint after normal session close

## Verified candidate (device repeat pending)

Device review3460536 identified cancelSource before queued saveDocumentCache.
Layer056 separates metadata checkpoint eligibility from live binary access:
BinaryDocument::canCheckpoint accepts unchanged, unpoisoned generations after
SourceLease::Cancelled, but rejects explicit Revoked, changed identity and already
poisoned access. It never reads resource bytes, replaces the lease or authorizes
a stream. Cancelled decoded bytes are discarded. BinaryDocument::valid/read still
permanently reject cancelled access; cache serialization does not revive it.

EngineDocument cache saving uses that metadata-only predicate plus the existing
resource error/readiness/key guards, and checks again after synchronous writing.
It does not write an unbuilt prefix. All rejection branches now emit a diagnostic
reason (no new UI wording). Engine cache versions, keys, user data/settings and
EPUB policy remain unchanged.

Tests added/strengthened:
- actual ReaderSession retained/close calls cancelSource then queued save; destroy
  retained DOM and require a subsequent separated session parsed-cache hit;
- session fixture obtains the production endpoint fingerprint, not an empty
  direct-factory default; force mode is limited to the test;
- engine fixture saves after cancellation, reopens with pages/cover/position, then
  verifies old binary access remains denied;
- explicit revoked source cannot save, changed/poisoned generations cannot be
  checkpointed. Existing stream cancellation tests remain in place.

Local10-layer SHA export/source/test parity and19 beta11 +6 script tests PASS.
No local Qt/CMake/Docker SDK. Native/Qt5 CI is verified below; device repeat is
not yet verified.
This change targets the missing close-time cache. It does not remove the expensive
original fingerprint/index scans: a warm parsed cache still needs authorized
source checking and currently reconstructs the binary index. Do not promise that
opening becomes instantaneous or repeat the host timing as a device estimate.

## Native/Qt5 evidence and handoff

Runtime717add336769b67c96aa7d87358fae02e03065b2 / build100097,
[CI47432668188](https://github.com/Mutaracha/kobalt_ru/actions/runs/47432668188):
all four jobs PASS. This includes model.fb2-cache-session's actual separated
ReaderSession retained/cancel/queued-save/new-session path, engine cancelled-save
and denied cancelled-read/revoked-save assertions, and the existing focused gates.
No claim of a measured native RED run of the old code; the old failure was
established from device evidence and the exact call ordering.

The unchanged original also opens:1728 pages,55 chapters,1195ms inspection,
11372ms total, peak74788KiB on Linux. This is the existing host opening probe,
not a before/after device reopening measurement.

Primary device candidate with the existing compatible Bootstrap/resources:
[reader overlay, 6,967,520 bytes](https://github.com/Mutaracha/kobalt_ru/actions/runs/47432668188/artifacts/15895870670).
No Bootstrap, assets or font/style payload changed. For an initial install or
incompatible Bootstrap/resources only:
[full candidate, 48,456,734 bytes](https://github.com/Mutaracha/kobalt_ru/actions/runs/47432668188/artifacts/15895395861).
Both remain device-unverified for this fix. Preserve the existing profile backup
contract; no schema migration/cache-version bump is involved.

Target retest: open the same original, let background pagination finish, close
normally, then reopen. Compare document-cache-save saved=true, subsequent
model_cache_hit=true and timings with the prior70/91s run. Confirm embedded cover,
position and binary reads in the new session. Keep cancellation/explicit revocation
fail-closed; do not reopen the old stream. If a save is still refused, the new
document-cache-rejected reason identifies the guard instead of a bare saved=false.
The next optimization remains redundant authorized inspection/index rebuilding,
not a smaller prefix or reduced-image book.

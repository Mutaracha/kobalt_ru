# Separated FB2: checkpoint after normal session close

## Candidate (native/Qt5 CI pending)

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
No local Qt/CMake/Docker SDK. Native/Qt5 CI and device repeat are not yet verified.
This change targets the missing close-time cache. It does not remove the expensive
original fingerprint/index scans: a warm parsed cache still needs authorized
source checking and currently reconstructs the binary index. Do not promise that
opening becomes instantaneous or repeat the host timing as a device estimate.

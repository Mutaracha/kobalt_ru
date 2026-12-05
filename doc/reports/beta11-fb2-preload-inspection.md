# Separated FB2 preload inspection contract

## Confirmed source defect and device correlation

Device f17c339 has two book-preload ready=false attempts with index rejection
at0ms and a generic readable-text failure. Source trace at runtime4ffca513:
ReaderCoordinator::startPreload in platforms/kobo/common/reader_coordinator.cpp
passes localResourceFactory(path, preload.lease), leaving its optional fingerprint
empty. In contrast, normal LocalPublication resources carry the endpoint's
inspection fingerprint. BinaryIndex::build rejects any key not64 bytes before
reading input. This is a confirmed missing-key defect in the actual preload call
path, consistent with (but not directly reason-logged in) those0ms device failures.
It is not evidence of Nickel refusing the book, cache corruption or a crash.

OpeningJob already computes Publication's fingerprint on the worker before it
constructs resources. Layer059 forwards this value through an optional ResourceCache
inspection callback before any binary/readability probe. Local separated access
accepts the value only if its key is absent or equal; an existing different
endpoint key fails closed. Ordinary EPUB/native transports without this callback
retain their previous behavior. No new source scan is added.

This callback supplies a cache/content key, NOT authorization. The new access
still needs its live SourceLease, fresh descriptor/path identity and full source
hash during binary index build or disk-index verification. It does not restore
cancelled/revoked access, trust size/mtime, or substitute an arbitrary caller key
for verification. fresh/rebind carry the inspection callback with the other
access callbacks. No book/profile/cache schema bump or UI/font changes.

## Regression and diagnostics

model.fb2-cache-session's real ReaderSession separated fixture now opens through
the same keyless localResourceFactory as Kobo preload: cold preload-style session,
normal cancel/close/cache save, warm preload-style session, then normal endpoint
session cache hit. The fixture forces separation on a bounded valid FB2 rather
than reducing the user's original as a workaround. The coordinator GUI itself is
not run by this headless fixture. Engine tests check fresh callback propagation,
stale endpoint key rejection, explicit revocation and missing-key diagnostics.

fb2-binary-index adds rejection: lease-ended-or-missing, cancelled-before-open,
missing-inspection-fingerprint, file-open, source-size, source-identity,
index-build-N / cache-source-verification-N, generation-after-index or
 generation-after-cache-write. N is BinaryIndex::Error (1 Io,2 Changed,3 Cancelled,
4 Unsupported,5 Invalid,6 Limit). Success has an empty rejection string. Worker
inspection mismatch also emits resource-inspection-rejected. These are diagnostic
identifiers, not new translated UI wording.

## Validation and scope

Local patch apply and19 beta11 tooling +6 script tests PASS. No local CMake/Qt/
Docker SDK; native/Qt5 CI pending. No native RED run is claimed: the old failure
is established from the actual source path and the missing-key build precondition.
Device preload acceptance and timing remain pending.

This change repairs the preload contract and reuses the already computed key; it
does not yet eliminate the repeated full-source inspection/verification scans
that dominate warm total time. That optimization must retain a common authorized
generation boundary. First verify preload ready=true / no missing-key rejection
and foreground disk/model cache behavior on the original, then pursue scan fusion.

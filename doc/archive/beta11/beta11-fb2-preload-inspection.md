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

Local13-layer SHA/export/source/test parity and19 beta11 tooling +6 script tests PASS. No local CMake/Qt/
Docker SDK; native/Qt5 CI PASS (details below). No native RED run is claimed: the old failure
is established from the actual source path and the missing-key build precondition.
Device preload acceptance and timing remain pending.

This change repairs the preload contract and reuses the already computed key; it
does not yet eliminate the repeated full-source inspection/verification scans
that dominate warm total time. That optimization must retain a common authorized
generation boundary. First verify preload ready=true / no missing-key rejection
and foreground disk/model cache behavior on the original, then pursue scan fusion.

## Verified candidate / device handoff

Runtime3bdb6d4ebbb3ed024764ae8fdf1c611a89c404a8, build100102:
[CI47513951413](https://github.com/Mutaracha/kobalt_ru/actions/runs/47513951413)
all four jobs PASS: audit, updater safety, focused Linux and Kobo Qt5 package.
The actual ReaderSession preload-factory cold/warm/foreground regression and
engine stale-key/revoked/fresh binding assertions pass. Existing subprocess disk
index and close/cache checks remain enabled. Not a full upstream desktop suite
or physical-device acceptance; no native RED run is claimed.

Unchanged original host probe:1728 pages,55 chapters,1214ms inspection,
11844ms reader total, peak75064KiB. Standalone index cold5623ms/warm1226ms,
accounted metadata654567B. These are compatibility/per-stage host probes, not
proof of faster foreground or background opening on Kobo.

With the existing compatible Bootstrap/resources, primary artifact is
[reader overlay, 6,980,539 bytes](https://github.com/Mutaracha/kobalt_ru/actions/runs/47513951413/artifacts/15929574235).
Bootstrap/assets/font/UI payload is unchanged. For first install or incompatible
Bootstrap/resources only:
[full candidate, 48,470,585 bytes](https://github.com/Mutaracha/kobalt_ru/actions/runs/47513951413/artifacts/15930357650).
Use the existing profile-backup contract; no migration is added.

Device check: allow the existing automatic last-book preload its normal chance
to run at Home, then open the unchanged original, close Kobalt and reopen as
usual. Capture book-preload-end ready=true (unless legitimately cancelled),
fb2-binary-index success/rejection/metadata_reused and session totals. Cancellation
may still correctly produce ready=false; the target is absence of immediate
missing-key failures with a live source. Keep foreground position/cover/TOC/image
and disk/model-cache checks separate from preload acceptance.

Source inspection also located the remaining duplicate preflight scan:
ReaderCoordinator::preloadLastBook checks openLocalPublication on the record-writer
thread then discards its endpoint, while the normal plain_publication adapter
inspects the endpoint before OpeningJob inspects again. Those protection/routing
checks have NOT been removed here. The next scan-fusion step must explicitly
preserve protected-book rejection and descriptor/generation freshness, not simply
remove the earlier inspection or infer authorization from the extension.

Device note (log4316077): the previous file holds book-preload-end
ready=true/25574ms for the55-chapter original on this runtime (directory
11126ms, warm binary11261ms reused), the first device confirmation of the
repaired separated preload. A separated preload on the later059b runtime is
still unobserved; see the [device report](beta11-fb2-device-d2e1349.md).

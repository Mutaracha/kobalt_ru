# Common authorized generation: duplicate binary re-hash removed

## Candidate059b

Device ee4aaae shows a warm original open spending roughly11s in worker
directory inspection plus11s in binary verification. Both passes compute the
same digest, SHA256(length + all source bytes), in the same process seconds
apart under the same lease: Publication::inspectFb2 in OpeningJob, then
BinaryDocument::open re-hashing the bytes to confirm the disk sidecar. The
kosync digest reads only12x1KiB samples and is not a pass; cold index build
must read every byte to parse regardless.

Layer059b arms the file generation the worker inspection hashed. Publication
brackets its full content hash with descriptor identity (device, inode, size,
mtime/ctime, pathname still resolving to the same file); any change during the
hash disarms the generation. OpeningJob forwards it through a new optional
ResourceCache binding beside the059 fingerprint callback. BinaryDocument skips
its warm re-hash only when the sidecar fingerprint matches AND its fresh
descriptor identity exactly equals the inspected generation. Every other case
(empty identity for archives/buffers/unsupported hosts, mismatch, cold build)
fully verifies as before, with unchanged rejection strings.

No size/mtime-only grant, persisted trust token, static memo, reduced book or
skipped worker hash. An identity without the inspected fingerprint authorizes
nothing. Revocation, cancellation, lease guards and per-access valid() checks
are untouched, so D03 ("no weakened guards for cache") holds: the skip reuses
the same identity-bracketing trust boundary that already guards every
post-open read. EPUB/protected routing is unchanged; the eager endpoint API is
unchanged. No user-data/schema/DOM-cache-version, Bootstrap, assets, fonts,
layout or UI wording changes.

Diagnostic fb2-binary-index gains verification_skipped. The original opt-in
gains ORIGINAL_AUTHORIZED warm_ms for the authorized warm open.

## Validation

Local15-layer SHA/export parity and19 beta11 tooling PASS;6 script tests PASS
on a pristine HEAD shadow (the worktree run keeps two pre-existing snapshot
dirt failures: untracked base ci.yml and missing external/* entries). No local
Qt/CMake/Docker SDK. Scoped CI47531158607 (run107, d2e1349): all four jobs
PASS — audit, updater-disabled, linux, qt5.

Two earlier runs failed on test-only issues, fixed without runtime changes,
and are not validation:47529990380 linked Publication into the minimal
binary-index target (fixed by bracketing the inspected hash directly), and
47530381260 bound a pre-mutation test identity after fixture restore (fixed by
re-inspecting the restored file).

Engine tests: buffer inspection arms no generation; file inspection arms a
stable generation; cold build and generation-less/foreign-generation warm
opens fully verify; the inspected generation skips only the re-hash with exact
content and lazy reads; a source replaced after inspection is rejected by full
verification despite the stale generation; identity without fingerprint opens
nothing; ordinary access ignores the bind; revoked access refuses it. The real
ReaderSession separated fixture asserts cold builds fully verify and both warm
cycles skip. Original opt-in asserts the authorized warm open skips with
identical structure/ids.

Original opt-in (Linux annotations, host only): reader1728 pages/55 chapters,
inspect1387ms, total14071ms, RSS76508KiB; endpoint eager1388ms deferred0ms;
binary index cold6679ms warm1411ms metadata654567B; authorized warm12ms with
skipped=1 and identical structure/ids;203MiB source,501999B structure,188
resources, sampled lazy reads verified. The authorized comparison is separate
from normal reader timing and proves nothing about the device.

Qt5 candidate plus reader-library overlay uploaded, device unverified:
run47531158607 artifacts reader-library6982826B (15937990912) and
candidate48471758B (15937836350).

Device follow-up: unchanged original open/close/relaunch as usual, collect
fb2-binary-index verification_skipped/metadata_reused/elapsed_ms, session
prepare/total, worker directory and binary index timing, model cache,
cover/position/TOC/cancel. Predict no number until measured. The target is one
fewer full raw-source pass on warm opens, NOT removal of the worker inspection
hash or the cold build read. EPUB protection and routing remain explicit
non-regression requirements.

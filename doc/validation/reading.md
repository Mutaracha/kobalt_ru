# Startup and reading checks

Label `reading`. Build `mac-tests`, then run `ctest --preset mac -L reading` from `platforms/desktop/`. `ctest --preset mac -N -L reading` lists its tests.

These checks cover empty-library startup, opening books, rendered pages, page turns, saved positions, opening failures and cancellation, the feature tour, reader sessions, the opening cover, local resources and archives. [Test inventory](../validation.md#test-inventory) lists the desktop checks.

`model.resource-cache` checks compacted resource tails with different transfer chunk sizes, reads across block boundaries, empty resources, many small chapters, mixed-size eviction and failed-load accounting. Near the budget, it checks that compaction keeps the original block instead of exceeding the limit.

`ui.openingCoverLayout` checks cover placement, the centred group with a cover of any shape and with the logo, the text's distance from the cover's bottom edge, immediate branding, first-frame tile covers, native handoff and missing-cover fallback. `ui.openingHandoffLayout` checks that protected and remembered native routes keep the normal cover, bar and status positions, complete the bar, and show the destination and redirect icon in both themes, including missing covers and small screens. `ui.openingCoverUpgrade` checks sharper cover selection and asynchronous replacement of a displayed thumbnail. `ui.openingCoverDamage` checks that identical displayed pixels do not repaint, changed covers damage only their own surface, and progress leaves the cover untouched. `ui.openingMessages` checks both initial messages, the shared delayed message and the centered, fixed status area. While the source check runs, the status area names it once (`opening.verifying`); repeats, fallback and the delayed message keep their existing text without extra repaints. `engine.local-reader` checks that reuse notifications agree with retained and parsed-book cache hits, including cache invalidation and cancelled opening. The loading gallery includes preparing, reopening, delayed status, missing cover and native handoff. These checks do not measure physical Kobo flashes or cover-loading latency.

## FB2 whole-book session boundary (beta9 migration)

`session.fb2-session` runs the real ReaderSession in Accurate and Hybrid modes
with a generated multi-page raw FB2. It checks exact whole-book frame/progress
values, four turns, font/viewport reflow with the same source anchor, layout
revision changes, zero-based session bookmark pages and isolated semantic preview
ownership. Engine::bookPages remains one-based; ReaderSession's display labels
are zero-based. No device result follows from this check.

Build `kobalt-fb2-session-tests` and run `ctest --preset linux -R
'^session.fb2-session$' --output-on-failure` from platforms/desktop in the pinned
native SDK. The focused Kobo workflow also builds/runs it.

`session.reading-book` also forces a chapter-local EPUB session, visits its last
local page before the final book fragment, and rejects an early finish offer.
The saved library percentage must equal ReaderSession's whole-book percentage,
not the local chapter percentage. This is independent of a device finish-dialog
check and does not verify the native save-epoch lifecycle.

## Separated FB2 persistent metadata (beta11 layer058)

Layer058 supersedes057's process-only memo: closing a book closes Kobalt in the
normal Kobo workflow. Test a new process/library instance, not only a new document.
`model.fb2-binary-index` launches a subprocess to require disk metadata reuse,
and checks corruption, malformed envelope lengths/version/trailing bytes, empty
resources/types, stale same-size source, changed-key replacement, cancellation,
revocation, metadata budget and unwritable cache fallback. Fresh access still
hashes every source byte and has its own lease/descriptor/decoded cache.
`engine.fb2-engine` checks persistent binary hit on a second opening in addition
to parsed-cache pages/cover/position and cancel-before-save coverage.

[Current candidate and evidence](../reports/beta11-fb2-persistent-index.md).
Device check: original first opening creates sidecar; close Kobalt and relaunch,
then inspect fb2-binary-index metadata_reused/elapsed_ms, parsed model-cache hit
and session total. Confirm cover/exact position/TOC/images and cancellation. The
readability probe now prepares binary access before ordinary resource transfer,
so its cost is in the index diagnostic rather than old resource request_ms alone.
No claim that remaining full Publication scans are removed.

## Separated FB2 preload inspection (beta11 layer059)

`model.fb2-cache-session` uses the actual keyless localResourceFactory from Kobo
preload in a real ReaderSession: cold close/save, warm preload-style session,
then normal endpoint reopen. `engine.fb2-engine` also checks fresh inspection
binding, stale endpoint rejection, revoked source denial and missing-key reason.
The coordinator GUI is not exercised by this headless factory/session test.
OpeningJob passes its already computed fingerprint before the readability probe;
new binary access still verifies all source bytes under its own lease.

[Build100102 / scoped CI47513951413 and handoff](../reports/beta11-fb2-preload-inspection.md).
Device follow-up: observe normal automatic preload at Home and opening of the
original; inspect book-preload-end ready plus binary success/rejection and model
cache. Legitimate cancellation remains allowed. No new device timing acceptance
or removal of duplicate inspection scans is implied by these tests.

## Raw FB2 worker preflight (beta11 layer059a)

Kobo foreground and last-book preflight use openLocalPublicationForWorker. Only
recognized raw FB2 takes a bounded64KiB head probe; OpeningJob must then inspect
and hash the source before any cache/layout use. EPUB/ZIP/unknown inputs retain
eager protection checks. The eager openLocalPublication API remains available to
callers that do not run OpeningJob. A raw-head-only endpoint supplies no content
key and cannot authorize separated BinaryDocument by itself.

`model.local-resources` asserts the diagnostic probe bound in an initialized,
in-memory diagnostic context and checks ordinary/protected EPUB with a decoy FB2
member. The focused CI explicitly builds/runs it. `model.fb2-cache-session` uses
the deferred endpoint for cold/warm and existing subprocess checks; replacing the
input after probing must fail despite existing caches. Engine tests assert the
unbound endpoint is denied until inspection binding. The original opt-in compares
eager/deferred endpoint timings separately from its normal reader timing.

[Implementation and CI47520644194 evidence](../reports/beta11-fb2-worker-preflight.md):
all four jobs PASS on run104/b496c295; host original reader11502ms, endpoint
eager1200/deferred0ms, index cold5396/warm1195ms (not device timing).
Device acceptance pending: endpoint raw-head-only/probe_bytes<=65536, unchanged
original prepare/total, worker directory/index verification, model cache and
cover/position/navigation/cancellation. Two full worker passes still remain.

## Common authorized generation (beta11 layer059b)

Worker FB2 inspection arms the file generation its full content hash brackets.
OpeningJob forwards it beside the059 fingerprint; warm binary reuse skips its
duplicate full re-hash only on exact fingerprint plus descriptor identity
match. Archives, buffers, unsupported hosts, cold builds and any mismatch keep
full verification with unchanged rejections. Identity alone authorizes nothing.

`engine.fb2-engine` checks generation arming/stability, verified fallback for
missing/foreign generations, stale-generation rejection of a replaced source
and bind channel behavior. `model.fb2-cache-session` asserts cold separated
builds verify and warm cycles skip. The original opt-in reports an authorized
warm open separately from its normal index timing.

[Implementation and CI47531158607 evidence](../reports/beta11-fb2-authorized-generation.md):
all four jobs PASS on run107/d2e1349; host index warm1411ms, authorized warm
12ms skipped=1 with identical structure/ids (not device timing).
[Device evidence](../reports/beta11-fb2-device-d2e1349.md): two warm foreground
opens total16682/13908ms, binary110/118ms with verification_skipped=true and
empty rejection, worker directory ~11-12s remaining; model cache hit,55
chapters, saved caches, no pressure. Same-process pair; cross-process sidecar
reuse with skip shown by the first open. Still open: page turns/TOC navigation
on the original, separated preload and cancellation on this runtime.
Device acceptance pending: fb2-binary-index
verification_skipped/metadata_reused/elapsed_ms, session prepare/total, worker
directory timing, model cache and cover/position/navigation/cancellation. The
worker inspection hash and the cold build read remain by design.

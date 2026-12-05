# Raw FB2 worker-only full inspection: first redundant scan removed

## Candidate059a

Kobo's plain publication adapter previously called openLocalPublication, hashing
all raw FB2 bytes before OpeningJob performed the same full inspection/hash on
the engine worker. Last-book preflight on the record writer also inspected and
discarded an endpoint before starting the worker. Deviceee4aaae shows roughly11s
preparation plus11s worker directory and11s binary verification.

Add an explicit openLocalPublicationForWorker API. Only recognized raw FB2 within
the existing32-byte–256MiB bounds takes a head probe of at most64KiB. It returns
a keyless endpoint, NOT a validated generation. Only the Kobo plain adapter and
last-book preflight opt in. Both still run OpeningJob, which fully inspects and
hashes the current source BEFORE factory/cache/layout use. Layer059 passes that
key to local resources. BinaryDocument still independently verifies full source
bytes and its live lease/descriptor/path generation on disk-index reuse/build.

No size/mtime-only grant, persisted trust token, static memo, source replacement,
reduced book or skipped worker hash. Input changed after the head probe must be
judged by the worker, not by the old probe. Malformed raw XML still fails importer
validation; the probe was never full XML validation even in the eager API.

EPUB, ZIP/unknown and unrecognized raw heads fall back to existing eager Publication
inspection, including LCP/protected metadata rejection. A FictionBook tag inside
a ZIP member is not a raw-root match. Existing eager openLocalPublication remains
unchanged for direct engine/resource and standalone callers, so no keyless endpoint
is silently handed to callers that do not use OpeningJob. No user-data/schema/
DOM-cache-version, Bootstrap, assets, fonts, layout or UI wording changes.

Diagnostic local-publication-inspection reports mode=raw-head-only, probe_bytes
and worker_inspection_required=true, or mode=full on the original inspection.
Head recognition itself is not opening success or authorization.

## Validation

Local14-layer SHA/export parity and19 beta11/6 script tests PASS (no local
Qt/CMake/Docker SDK; host numbers are not device timing). Scoped CI47520644194
(run104, b496c295): all four jobs PASS — audit, updater-disabled, linux, qt5.
Focused Linux builds/runs model.local-resources: bounded64KiB raw probe,
ordinary EPUB, protected EPUB containing a decoy FB2 member, missing input, plus
existing CRC/transport/cancellation checks. Engine fixture asserts a head-only
separated endpoint cannot construct BinaryDocument without worker inspection
binding. Real ReaderSession cold/warm/process tests use the worker endpoint;
preload factory tests remain keyless. A session test replaces the input AFTER
the probe and requires worker rejection despite existing caches.

The first run47519947317 failed only on the new observer test setup: a diagnostic
observer receives nothing until the diagnostic context is initialized, even with
file writes disabled. Fixed test-only by b496c295; no runtime change. The failed
run is not validation and must not be cited as test evidence.

Original opt-in (Linux annotations, host only): reader1728 pages/55 chapters,
inspect1190ms, total11502ms, RSS74708KiB; endpoint eager1200ms deferred0ms;
binary index cold5396ms warm1195ms metadata654567B;203MiB source,501999B
structure,188 resources, sampled lazy reads verified. The endpoint comparison is
separate from normal reader timing and proves nothing about the device.

Qt5 candidate plus reader-library overlay uploaded, device unverified:
run47520644194 artifacts reader-library6978950B (15933590837) and
candidate48468931B (15933470950).

Device follow-up: unchanged original open/close/relaunch as usual, collect endpoint
mode/probe_bytes, session prepare/total, worker directory and binary index timing,
model cache, cover/position/TOC/cancel. Predict no number until measured. The target
is one fewer full raw-source pass before the worker, NOT elimination of the two
remaining worker inspection and binary verification passes. EPUB protection and
routing remain explicit non-regression requirements.

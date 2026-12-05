# Device check ee4aaae: preload scope and warm FB2 opening

## Inputs and identity

Original archive `external/reports/3bdb6d4e/diagnostics.zip` is preserved by upload
commit ee4aaae6397859711b7d609461e9574aeaa38ff1 (59775 bytes); unchanged here.
ZIP CRC PASS; all1874 JSONL records parse. Runtime startup explicitly identifies
3bdb6d4ebbb3ed024764ae8fdf1c611a89c404a8, source_modified=false, Qt5.2.1,
firmware4.38.23852 (CI build100102). Times below reproduce device clocks.
The log begins with historical PID218 USB events; measured openings belong to
PID214 startup11:53:48.215Z. Later startups at11:58:16/12:00:01 have no captured
openings, so they cannot demonstrate repeated opening after those restarts.

## Preload: successful, but NOT the separated large-book case

11:53:59.035–11:54:00.193Z: book-preload-end ready=true, elapsed1157ms;
worker1154ms, directory31ms, parsed model cache hit, save=true/1ms.
No failed open-end or resource-inspection-rejected appears in this capture.

However this preload transfers574661 bytes, reports76 chapters, and emits NO
fb2-binary-index event. The later original large-book state has55 chapters and
requires the separated binary callback. Therefore do not report1.157s as the
opening time of the203MiB original, nor call it device acceptance of the fixed
missing-fingerprint path. It is successful ordinary FB2 preload, consistent with
a different last book. Its exact identity is not logged in the preload event.
The large separated preload regression remains CI-verified, device-unverified.
This observation does not require repeating the previously accepted footnote or
sleep checks, and does not imply the user followed an incorrect test workflow.

## Original large book: both disk caches work

Final state names the original `Cat_Cat - Техногенные катастрофы I.fb2`,432 pages,
55 chapters, page3, nonempty source position. Foreground measurements:

| Metric | First foreground open | Reopening |
| --- | ---: | ---: |
| Reading UTC |11:55:39.580Z|11:56:28.606Z|
| Session total |40099ms|36068ms|
| prepare_ms |13170|11414|
| load_and_layout_ms |25096|22982|
| Binary metadata_reused |true|true|
| Binary index elapsed |11287ms|11320ms|
| Binary success / rejection |true / empty|true / empty|
| Worker directory |11142ms|11194ms|
| Worker model load |2346ms|218ms|
| Model prepare / parse / paginate |1790 /71 /12ms|20 /49 /11ms|
| Resource request |26.375ms|26.474ms|
| Close save |true /9ms|true /1ms|

Both parsed model caches hit; layout policy_match=true, reasons=0, rejected=0.
No recorded image failure/image_error. This is telemetry, not visual certification
of every image, exact saved-position fidelity, TOC or interactive cancellation.

The first index hit occurs after a new startup with no preceding binary build in
that startup's capture. Layer058/059 has no static memo; this supports persistent
disk reuse across startup, not only repeated access to a live BinaryDocument.
The two foreground openings themselves share the same startup epoch.

Previous runtime4ffca513 reopening:36084ms; now36068ms (16ms difference).
Treat these as effectively the same performance, not an additional speedup from
layer059. The fix concerned a missing preload inspection key, not removal of
full source scans. The first foreground open has larger model/font preparation;
it is still a disk-index/model-cache hit, not cold binary-index construction.

Warm worker total22770ms is dominated by directory11194ms plus index full-source
verification11320ms; model218ms is small. Another11414ms is in session preparation.
Three roughly11-second passes remain the optimization target. Transfer request
~26ms excludes index preparation and must not be compared alone with old37.7s.

## Memory and suspend

All records in the archive: sampled and cumulative process RSS maxima168860KiB
(about164.9MiB), no memory_pressure=true. Sampling is not a device memory bound.
During first foreground opening BOOTTIME−MONOTONIC stays57318–57319ms;
during second59031–59032ms. No appreciable suspend interval explains either
loading duration. Sleep intervals outside loading are not added to opening time;
canSuspend eligibility does not establish an initiator.

## Current acceptance and next action

Confirmed in this capture: ordinary preload succeeds; original large-book disk
metadata and parsed-model cache hits; successful normal saves; no recorded open
failure. NOT established: large separated preload ready=true and its exact
missing-key regression on device. No need to call the whole optimization done.

Next implementation target remains a shared authorized inspection/generation
contract to avoid duplicate full hashes while preserving protected-book routing,
source mutation detection and cancellation. Preserve a distinct last-book preload
check when the large original actually becomes that target. No runtime changes,
build dispatch or new package were made for this review.

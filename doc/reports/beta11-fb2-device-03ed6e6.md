# Large FB2 after close/checkpoint fix: device evidence03ed6e6

## Inputs and identity

Upload commit03ed6e6be74ef0e7c523f48b5e38fa2122fe30bc preserves
external/reports/717add33/diagnostics.zip verbatim. ZIP CRC PASS; all71381
JSONL records across current and previous files parse. Historical records include
6159b5e7: do not attribute those to the new runtime. Current startup explicitly
identifies717add336769b67c96aa7d87358fae02e03065b2, source_modified=false,
Qt5.2.1 / firmware4.38.23852. Companion sleep-4.log is retained verbatim here.
Dates below reproduce device clocks, not the analysis date.

## Observed result

Close/checkpoint correction is confirmed on device: both completed openings have
model_cache_hit=true, document_cache_hit=true, layout policy_match=true,
rejected=0; both normal closes report document-cache-save saved=true (2ms,1ms).
The second opening follows the first successful close. retained_book_hit=false:
this is disk model-cache reuse, not an in-memory retained-book shortcut. Already
the first completed opening is a cache hit; this capture does not show creation
of that initial cache, so do not label it a cold parse.

| Session metric | First completed opening | Reopening |
| --- | ---: | ---: |
| Session total |72196ms|62501ms|
| prepare_ms |19890|11395|
| load_and_layout_ms |50390|49391|
| Resource request/load |37660.854ms|37733.841ms|
| Worker directory inspection |11142ms|11241ms|
| Model load (worker) |1306ms|208ms|
| Model prepare / parse / paginate |667 /73 /10ms|8 /51 /11ms|
| First loading frame |657ms|389ms|

First reading state:22:24:44.539Z; second:22:27:05.099Z. The session total is
not the same boundary as open-end (50132ms/49195ms), nor reader-shown
(72254ms/62557ms). The first route includes an interrupted worker attempt:
22:23:29.629–22:23:48.725Z, error.opening_interrupted,19096ms, followed by a
successful worker attempt. Do not count that interruption as a crash or assert
its initiator. It makes the first opening unsuitable for clean before/after
latency comparison.

Prior6159b5e7 run reported70312/91137ms with cache misses and saved=false.
Reopening now takes62501ms (28636ms, about31.4%, below that prior reopening),
but these are single observations, not a controlled benchmark; the previous
first run used startup-slice/background pagination. The mechanism improvement
is much firmer than any generalized speedup claim.

## Remaining bottleneck

The cache now works. It is not the cause of the remaining minute-long opening:
reopening spends about37.7s in resource preparation and11.2s in worker directory
inspection, while cache/model load is208ms and pagination11ms. These approximately
49s dominate load_and_layout49391ms. Existing source tracing associates the
resource interval with separated binary source/index construction; the current
log does not subdivide that interval enough to attribute every millisecond to
CPU versus storage. The prior full inspection/index path remains the next target.
Do not weaken source identity/revocation checks, decode all images, or reduce the
original book as a performance substitute.

## Memory, sleep and acceptance limits

Current-runtime sampled maximum RSS171976KiB, cumulative peak172460KiB
(about168.4MiB), no logged memory_pressure=true. This is not a full device memory
bound. No image failures/image_error in session resource stats; final state has
55 chapters. These facts do not visually certify all images or exact position.

BOOTTIME minus MONOTONIC stays approximately9736ms through the first opening and
19419ms through the second (only millisecond sampling skew). No appreciable
suspend duration explains either loading interval. sleep-4.log shows build173
hook, ours=allow, foreign chain frequently denying, holders=0. canSuspend is an
eligibility answer, not identification of a sleep initiator; this does not reopen
the previously closed sleep scope or prove who initiated any sleep.

Accepted by evidence: normal close saves and subsequent disk model-cache/layout
reuse. Still unverified: visual cover/all images, exact saved-position fidelity,
TOC navigation and interactive cancellation acceptance. Next action: eliminate
redundant full source inspection/index work with authorization and mutation
regressions, then remeasure the same original on device.

# Large FB2 persistent index: device review f17c339

## Provenance and checks

Upload f17c3398900943db1290de3fa00c6e2e747db6bb adds the original
`external/reports/4ffca513/diagnostics.zip` (641880 bytes), unchanged by this review.
ZIP CRC PASS; all36050 JSONL records parse. Files: events.jsonl, session-context,
session and state reports. A retained session record at23:18:30Z contains the old
62501ms result; it precedes the new runtime startup and is not a new measurement.
Device clock timestamps below are reproduced verbatim, not treated as analysis date.

New startups identify runtime4ffca5138504700626c469cda2d1eb1daec06d7f,
source_modified=false, Qt5.2.1, firmware4.38.23852 (CI build100101). The log has
multiple startup epochs, including reused PID217: PID alone cannot identify an
OS-process lifetime.

## Completed openings

| Metric | First successful opening | Following reopening |
| --- | ---: | ---: |
| Reading state UTC |23:46:58.976Z|23:47:51.495Z|
| Session total |61481ms|36084ms|
| prepare_ms |13693|11449|
| load_and_layout_ms |45945|22944|
| Binary index success |true|true|
| Disk metadata_reused |false|true|
| Binary index elapsed |31510ms|11266ms|
| Worker directory inspection |11688ms|11196ms|
| Worker model load |2423ms|219ms|
| Model prepare / parse / paginate |1832 /68 /11ms|20 /48 /12ms|
| Resource transfer request |26.516ms|28.078ms|
| Parsed model/layout cache |hit / accepted|hit / accepted|
| Close document-cache-save |saved=true /1ms|saved=true /1ms|

Both layout checks: policy_match=true, rejected=0, reasons=0. Neither is a cold
DOM parse; the first is cold only for binary metadata. Final state:432 pages,
55 chapters, page3, a nonempty source position. Resource stats show no image or
request failures; this is not visual acceptance of every image or exact location.

The new stage placement matters: index construction/verification now occurs
before ordinary resource transfer, so26–28ms request_ms is NOT evidence that
all former37.7s resource work vanished. On the warm opening the worker spends
about11.2s inspecting the source and11.3s verifying the cached index's source.
Those explain almost all22.72s worker open-end; session total adds another11.45s
preparation plus handoff/UI. Session total and worker open-end are different clocks.

Warm index stage falls31510→11266ms (20.244s); session falls61481→36084ms
(25.397s). Against prior03ed6e6 reopening62501ms, observed36084ms is26417ms
lower (about42.3%). These are individual device runs, not a controlled benchmark.
CPU samples differ (including198000kHz at cold completion vs996000kHz warm),
so do not isolate decoder speedup from this evidence or extrapolate ratios.

### Lifecycle boundary

The successful pair has the same startup epoch, continuous monotonic clock and
PID217; no new startup appears between its normal book-close and next opening.
Do not label this pair proof of a fresh OS-process restart. This does not dispute
the user's normal UI workflow (book close closes Kobalt). Runtime058 has removed
the process-local memo: metadata_reused=true selects its disk-load path, not a
hidden static memo. Thus disk-index reuse on device is confirmed, while strict
fresh-process persistence is covered by native subprocess tests and is not
independently demonstrated by the successful pair in this capture.

## Other attempts: do not hide the failures

-23:21:26.866Z book-preload-start →23:21:40.447Z ready=false: worker13578ms,
  directory13576ms, index success=false/elapsed0ms; error code
  error.nickel_did_not_supply_readable_publication_text.
-23:23:05.211Z book-preload-start →23:23:19.869Z ready=false: worker14656ms,
  directory14654ms, index success=false/elapsed0ms, same generic error.
  These are background preload failures, not completed reader openings. Their
  error label does not prove Nickel refused bytes: the local-source adapter uses
  that shared failure path too. Immediate index rejection needs source tracing
  and a preload regression (lease/key/descriptor/cancellation prerequisites).
  The current diagnostic has only success=false, not the exact rejected guard;
  no exact root cause is established by these logs. Do not call them corruption
  of the persistent index, user cancellation or crashes without more evidence.
-23:24:28.916–23:25:02.844Z: interrupted opening; worker33929ms, index22830ms
  success=false, session cancelled at23:25:03.440Z. This is an interruption,
  not evidence of a completed open or crash. Initiator is not identified here.

Thus the capture confirms a successful disk path and latency reduction but not
an error-free startup/preload lifecycle. Preload failures remain a follow-up.

## Memory, suspend and remaining work

For records after the new runtime's first startup: sampled RSS maximum174948KiB,
cumulative peak176004KiB (about171.9MiB); no logged memory_pressure=true.
This is process sampling, not a bound on total device memory.
BOOTTIME−MONOTONIC stays131501–131502ms throughout both successful openings:
no appreciable suspend duration accounts for their latency. No sleep initiator
is inferred from eligibility calls; previously accepted sleep scope stays closed.

Next work:
1. Trace/reproduce the two immediate preload index rejections and expose their
   guard reason; cover the actual preload resource factory, not just direct engine.
2. Reduce repeated full-source inspection/hash passes through a common authorized
   generation contract. Warm disk cache still needs source verification; do not
   replace it with size/mtime or trust an unverified caller fingerprint.
3. Remeasure the unchanged original and continue exact-position/TOC/image/cancel
   acceptance. No further build is produced by this docs-only review.

## Subsequent source trace

Layer059 identifies a concrete missing-fingerprint defect in the actual keyless
preload factory. OpeningJob had computed the fingerprint but did not forward it.
[Source fix, regression and CI](beta11-fb2-preload-inspection.md) record the later
finding. The original device log still lacks a rejection reason; this addendum
must not be read as an additional device test or acceptance of the new candidate.

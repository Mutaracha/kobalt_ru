# Device check of the authorized generation (log4316077, runtime d2e1349)

## Source

`external/reports/d2e1349/diagnostics.zip`,814253 bytes, CRC intact:1930 current
plus39514 previous records, all parse. Runtime d2e1349 (059b),
source_modified=false; the previous file also holds 3bdb6d4e (059) history,
kept separate below.

## Warm original opens with the skip (059b evidence)

One d2e1349 process (started15:48:18, no restart inside) opened the unchanged
original foreground twice (endpoint raw-head-only, probe65536B, main thread):

| open | total | prepare | load/layout | open-end | binary | directory |
|---|---|---|---|---|---|---|
| 1,15:53:24 |16682ms |1050ms |13815ms |13557.7ms |110ms |12289ms |
| 2,15:53:50 |13908ms |442ms |11807ms |11695.1ms |118ms |11329ms |

Both: fb2-binary-index success, metadata_reused=true,
**verification_skipped=true**, rejection empty; model_cache_hit=true,
reasons=0/rejected=0/policy_match=true/saved_inputs_valid=true;
document_cache_hit=true;55 chapters ready with count cache hit; first frame
414/395ms; requests=1/failures=0, transferred501999B, no image errors;
document-cache-save saved=true/1ms; exit-checkpoint saved=true/438,442ms;
book-close totals1760/1552ms. State:55 chapters,432 pages, page3, position at
section[1] title, one image view with zoom2.08 recorded. Max sampled RSS
179184KiB, no memory_pressure flag. No sleep-start/end inside either
open-start/open-end window; USB ran only after both closes.

Against ee4aaae warm opens on3bdb6d4e (totals40099/36068ms, prepare13170/11414,
load/layout25096/22982, binary11287/11320): the duplicate re-hash is gone and
totals roughly halved. Worker directory inspection stays ~11-12s — the one
remaining full pass, by design. The first open reuses a sidecar that predates
this process, so cross-process warm reuse with the skip is demonstrated, even
though the two opens share one process (no restart between them).

## Not observed here, still open

No page turns or TOC jumps on the original (turns in this log belong to a
small book); no separated preload on the059b runtime (its preloads here are
the ordinary76-chapter book); no cancelled opening. Cover acceptance stays
visual-only: first frames and an image view are logged, pixels are not in the
log. nickel-recent-book saved=false (warning) and native-export-end
failed/unknown at close checkpoints also occur on3bdb6d4e and small books, so
they are pre-existing Nickel-export quirks, not a059b regression; Nickel
progress stays valid with time-only writeback.

## Bonus: separated original preload on059 runtime

The previous file holds the first device observation of the059 fix working:
12:31 book-preload-end ready=true/25574ms with directory11126ms, warm binary
11261ms reused and55 chapters ready on3bdb6d4e. This closes the059 "device
preload pending" item for the059 runtime. Layer059b keeps that contract and
only adds the identity bind, but a separated preload on the059b runtime itself
is still unobserved and stays pending.

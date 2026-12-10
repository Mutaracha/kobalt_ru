# Device check of the folder 5ff7573 (log 8be07b3): still the 059f runtime

## Source

Two CRC-clean uploads under `external/reports/5ff7573/`, one device
session Dec 6 18:37–18:48 UTC. Despite the folder name, **the running
binary is b46a8fd (059f), build Dec 5 2026 19:54:08** — both `startup`
events (18:38:00, 18:46:52) report
`source_commit b46a8fd13e5836f7fc80302fe8efa6d076f17a87`. The 059g
checks (multi-book no-eviction, post-reboot gate hit) therefore did
NOT run; the user must install the newer build and re-run (the
step-by-step handoff now starts with a build-identity check).

| zip | window | events | content |
|---|---|---|---|
| `diagnostics.zip` | 18:37:14–18:48:39 | 19895 | 6 opens, 2 startups, reboot/restart at 18:46:52 |
| `userdata.zip` | profile dump | — | `.cache/` (1 cr3 + index) + legacy sidecars, see below |

Last book: `file:///mnt/onboard/Cat_Cat - Техногенные катастрофы I 2.fb2`
(55 chapters, 432 pages, fp `8eb41817…0c424`).

## Gate timeline: 059f behaviour, second confirmation

| UTC | book | directory | reused | note |
|---|---|---|---|---|
| 18:38:11 | 11-chapter book (unidentified) | 94ms | false | small hash |
| 18:43:16 | large (Cat_Cat 2) | 12448ms | false | cold full hash |
| 18:44:13 | small (658 pages) | 94ms | false | evicts the large record |
| 18:46:08 | large | 12382ms | false | **rehash after eviction** — single-slot reproduced |
| 18:46:52 | — | — | — | restart (startup, worker threads rotate) |
| 18:47:17 | large | 12382ms | false | **rehash after restart** — ino/dev miss reproduced |
| 18:47:52 | large | 0ms | true | hot reopen, zero-ms gate hit |

Every number matches the 059f device verdict
([first analysis](beta11-fb2-device-b46a8fd.md)): one transitional
hash per book switch, one per restart, instant while warm.

## Recount nuance for the P1/P2 report

- 18:46:08 (large, saved position): layout-check MISS, chapter-count
  55 chapters ready in 66ms with `cache_hit=false` — a slice-path
  recount on a retained open, P1-flavoured.
- 18:47:17 (large, post-restart): layout-check HIT, chapter-count HIT
  in 3.7ms — the parsed cache **survived the restart** here. The
  5036699 small-book post-reboot miss (P2) is therefore not universal:
  book- or timing-specific, still needs the instrumented build plus a
  `.cache` dump to resolve.
- No `document-cache-evicted` events: eviction was not exercised.

## Userdata inventory

```
.cache/8eb41817cafc-76c0c424.fb2.1ec737f2.0.cr3  308224B  parsed cache, fp matches state
.cache/cr3cache.inx                               105B  "CoolReader3 Document Cache Directory Index V1.01", 1 entry
.cache.fb2-fingerprint                             168B  v1 record KFB2FP01, checksum OK
.cache.fb2-index                                 582747B  KFB2IDX1 persistent index
```

The v1 record parses cleanly: size 212896551 (≈203MiB),
dev/ino 45827/332, mtime=ctime 1796495616, fp `8eb41817…` — the large
book's generation under the 059f full identity. No 059g slot files
(`.fb2-fingerprint-<hex>`) exist, consistent with the 059f runtime.

## Conclusion

- 059g device checks: NOT RUN (wrong binary on device). Re-run on the
  current build with the step-by-step handoff.
- 059f verdict: confirmed twice (eviction + restart miss), no
  regression, no new gate information.
- P1/P2: P1-shape recount seen again; P2 did not reproduce for the
  large book — narrowed, not closed.

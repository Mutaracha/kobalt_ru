# Device check of the 059f identity gate (log 5036699, runtime b46a8fd)

## Source

Three CRC-clean uploads under `external/reports/b46a8fd/`, all runtime
b46a8fd (059f), build Dec 5 2026 19:54:08, one device session Dec 6
10:43–10:53 UTC with a reboot at 10:51:04:

| zip | window | events | book at export |
|---|---|---|---|
| `diagnostics fb2.zip` | 10:43:07–10:46:14 | 9127 | `035-1-HYBRID10.fb2` (renamed `test & diagnostic/1. Виртуальный свет.fb2`, 1.1MiB) |
| `diagnostics epub.zip` | 10:46:48–10:47:54 | 2911 | `Кокаиновые короли1.epub` (renamed `tests/manual/books/publisher/Кокаиновые+короли.epub`) |
| `diagnostics fb2 large.zip` | 10:46:48–10:53:26 | 14368 | `Cat_Cat - Техногенные катастрофы I 1.fb2` (203MiB class) |

The epub/fb2 zips are ring slices without `startup`/`session-context`; the
large zip carries the full session including the reboot. No reading/engine
settings changed; all books started cacheless.

## Large-book session: the gate behaves as designed

| open (UTC) | book | directory | reused | elapsed | note |
|---|---|---|---|---|---|
| 10:46:55 | epub | 2ms | false | 8444ms | ZIP directory only, never hashes content |
| 10:47:25 | epub | 2ms | false | 223ms | instant reopen |
| 10:48:45 | large | 12437ms | false | 17942ms | cold: full hash, warms the record |
| 10:49:55 | large | 1ms | true | 621ms | hot |
| 10:50:20 | large | 0ms | true | 407ms | hot |
| 10:51:04 | — | — | — | — | REBOOT |
| 10:51:14 | large preload | 12341ms | false | 14809ms | invisible background hash, ready=true |
| 10:51:44 | large | 0ms | true | 340ms | hot: slot warmed by the preload |
| 10:52:07 | regular | 90ms | false | 7500ms | small file hash; **overwrites the slot** |
| 10:52:48 | large | 12343ms | false | 13845ms | **miss: slot holds the small book** |

Regular-FB2 session (fb2.zip): cold dir=88ms/reused=false/elapsed 2570ms,
then three gate hits dir=0/reused=true/elapsed 430–481ms. EPUB session:
dir=2ms always, reopens in ~200ms.

## Why the large book re-hashed after the regular FB2

Single-slot record, exactly as the 059f report predicted ("switching books
costs one transitional hash"). `.fb2-fingerprint` sits next to `.fb2-index`
under the shared `documentCache` prefix — one slot for all books. The
10:52:07 small-book open replaced `{identity, fingerprint}` of the large
book with its own; the 10:52:48 large open found a non-matching identity and
failed closed to the full 12.3s hash, rewriting the slot back. Nothing is
broken; the evidence matches the design doc line for line. Notably the
parsed-layout cache for the large book still hit at 10:53:02
(`fb2-cache-layout-check cache_hit=true`) — the hash ran while warm pages
sat ready, which is precisely the cost a per-book slot layout would remove.

## Why "fast after reboot" still hashed once

The 10:51:44 GUI open was instant (340ms) only because the background
preload had already hashed invisibly at 10:51:14–10:51:29. The record did
NOT survive the reboot as a *match*, but the file almost certainly survived
as *bytes*: the post-reboot layout check hit (`cache_hit=true` at 10:51:29
from the same `.cache` directory), and `prepareDocumentCache` deletes
nothing once its `.blaze-cache-v1` marker exists (one-time migration only).
With size/mtime/ctime persistent on disk, the differing component must be
the mount-instance part of the identity — `st_dev`/`st_ino`, which Linux
synthesizes per mount on FAT-family filesystems (Kobo `/mnt/onboard`).
So two distinct one-transitional-hash mechanisms, both fail-closed:
cross-book eviction (single slot) and cross-boot inode instability.

## Page calculation is a separate pass

The gate covers open latency (the hash), not pagination. The `РАСЧЁТ`
indicator still appears on warm regular-FB2 opens, but background engine
work drops ~10x (cold ~11s total vs ~1.2s warm), and warm large opens show
layout `cache_hit=true`. EPUB never hashes content, so it is instant by
construction. No action here; recorded to keep the gate's scope honest.

## Checklist results (from the run112 handoff)

1. Gate cold→warm: PASS (table above; ~12s toward ~1s total).
2. Edit re-hashes: NOT COVERED — no book edit in this session.
3. About credit screenshot: NOT COVERED — the uploaded screenshot shows the
   reader page (with `РАСЧЁТ`), not About.
4. No re-hash regression: PASS — `verification_skipped=true` on all warm
   FB2 opens; no new error/severity families (usual Nickel-export quirks).
5. Small-book smoke: PASS — 4x regular FB2 (incl. gate hits) + 2x EPUB, all
   healthy opens/closes on renamed in-git fixtures.

## Next-layer candidates (not decided)

- Per-book record slots (key by stable book key, bounded with eviction):
  fixes cross-book eviction; cross-boot still hashes once (identity).
- Boot-stable gate identity (drop the mount-unstable dev/ino, keep
  size+mtime+ctime): fixes cross-boot misses; weakens the gate on
  coarse-timestamp filesystems (same-size edit inside one mtime tick would
  miss, still loudly guarded by per-read SHA verification) — needs explicit
  agreement as a trust change.
- Both. No implementation started; awaiting scope decision.

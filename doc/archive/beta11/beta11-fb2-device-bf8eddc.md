# Device check of 059h (log 39e3dc9, runtime bf8eddc)

## Source

Two CRC-clean uploads under `external/reports/bf8eddc/`, one device
session Dec 6 20:28–20:36 UTC, 9 opens of two books: the large
`Cat_Cat - Техногенные катастрофы I 3.fb2` (55 chapters, 432 pages)
and the small book (658 pages). Runtime **confirmed** bf8eddc
(059h), build Dec 6 19:41:09 — the step-0 build check worked this
time. A real reboot sits at ~20:32 (`boot_ms` resets 399119→43946,
`monotonic_ms == boot_ms` right after). The final userdata dump
contains no `.cache/` at all — step 5 wiped it, as designed.

## Steps scoreboard

| step | expected | actual (UTC) | verdict |
|---|---|---|---|
| 0 build check | bf8eddc | `source_commit bf8eddc`, build Dec 6 19:41:09 | PASS |
| prep clean start | empty caches | clean (no legacy anywhere later) | PASS |
| 1 cold large | ~12s, reused=false | 20:29:33 dir 12424 false | PASS |
| 2 small, then large | large reused=true ~0ms | 20:30:30 small 93 false; 20:31:30 large **dir 4 true** | **PASS — no eviction** |
| 3 post-reboot large | reused=true | 20:32:46 **dir 12323 false** (full 11.3s rehash) | **FAIL** |
| 3b large reopens | warm | 20:33:29 dir 0 true, 20:33:37 dir 1 true | PASS |
| 4 single-book evict | this book's 2 slots gone | `evicted all=false fb2_removed=2` | **PASS** |
| 4b post-evict reopen | one rehash, then warm | 20:35:30 dir 11182 false → 20:36:14 dir 1 true | PASS |
| 5 clear all | `.cache/` gone, no sidecars | `evicted all=true fb2_removed=0`, dump confirms | **PASS** |
| 059h index slots | per-book index hits | `binidx reused=true` on every warm open incl. post-reboot (109ms vs 31.5s cold) | **PASS** |

059g's core promise (per-book slots, no cross-book eviction) is now
**device-proven**: dir 4ms hot reopen right after the small book.
059h's relocation, per-book index, both eviction wirings and the
legacy absence all behave exactly as designed.

## Step-3 failure: the gate missed across the reboot

The large record provably existed at 20:31:41 (two in-session hits
at 20:31:30/20:31:41); the reboot ~20:32 is the only intervening
event before the miss at 20:32:46, and hits resume at 20:33:29
after the miss rewrites the record. Content and size are proven identical
across the reboot (the fresh hash yields the same fingerprint:
parsed cache HIT, `binidx reused=true`, chapter-count HIT 3.7ms).
So the miss is the record compare itself — or the record's absence:

1. **Identity drift across the mount (lead).** Some stable field
   (mtime_s/ns, ctime_s/ns) reads differently under the new mount:
   FAT-family timestamp reinterpretation or driver-synthesized
   ctime. Note the 059f v1 record showed ctime==mtime exactly,
   which weakens (not kills) per-mount ctime synthesis.
2. **Record vanished.** No known deleter ran (no evict, prune
   budget 16 for 2 books, migration marker old). Needs a dump to
   rule in/out.
3. **Transient stat failure on the first post-boot open.**
   No mechanism (the same open read 203MiB fine). Distant.
4. **Slot-path instability.** Ruled out by design (deterministic
   SHA-256 of stable strings); would also break in-session hits.

Decisive next steps, cheapest first: (a) reboot → USB dump of
`.cache/` **without opening** → open → dump again; intact record
bytes across a miss prove drift, a missing record proves deletion;
(b) a diagnostics-only miss instrument logging fresh-vs-record
stable fields (and the absent/corrupt reason) on every gate miss —
one run then names the exact drifting field.

## Open-3 parsed-cache miss: P2 reproduced WITHOUT a reboot

Open 1 saved the large parsed cache at 20:30:17 (`saved=true`,
144ms). Open 3 (20:31:06, same boot, gate HIT in 4ms) missed it:
layout-check reads the stale sentinel (`saved_ss 265054395` /
`sheet 265054875` / `saved_style 0`) and re-parses the whole book
(22s, `model_load_ms 23740`). No reboot, no eviction, no prune of
cr3 files in between. The 5036699 P2 paradox is therefore an
in-process mechanism, not a reboot effect. Two candidates:

- **(a) Shared-index clobber + unindexed purge.** The small book's
  save (20:31:02) rewrites the shared `cr3cache.inx`; if its
  in-memory entry list lacked the large book, the rewrite drops
  the large entry, and the next open's `removeExtraFiles` deletes
  the now-unindexed large `.cr3` ("not specified in index").
  Supporting evidence: the 8be07b3 userdata index held exactly
  one entry after a multi-book session.
- **(b) Save/lookup name flip.** The background build saves
  position-stripped (`domVersion=CURRENT`) while the main open
  looks up with the saved position (`domVersion=saved.dom_version`):
  any divergence renames the file. This is the latent bug flagged
  in the recount report — possibly live, not latent.

One mid-check `.cache` dump (file names, index entries, stored
headers) **without clearing**, taken between steps 2 and 3,
discriminates: absent-but-indexed file → deleter (a); present file
under a non-looked-up name → flip (b); single-entry index after
two books → clobber confirmed.

## Recount notes

The 65ms chapter-count misses (opens 3 and 8) are cold-ish opens
(parsed miss → recount during rebuild), not P1's 10ms retained
early-out; `retained_book_hit=false` on all 9 opens, so no new P1
evidence either way. The post-reboot large open serves counts from
cache (3.7ms) — P2 stays unreproduced for the large book while the
small-book case stands.

## Minor observation

No `fb2-binary-index` event fired for the small open (20:30:30)
while every large open emits one. Behaviour is correct (the small
book's full build finished, `fullready 658 from_cache=false`);
the event path for that book just stays silent. Not a failure.

## Recommendations

1. Next device run, no new build: reboot → no-open `.cache` dump →
   open → dump (gate drift vs deletion); plus a mid-check dump
   after step 2 without clearing (parsed-miss mechanism).
2. Then a diagnostics-only miss instrument (fresh-vs-record stable
   fields on gate miss; save/lookup cache names on parsed miss)
   to name exact fields — one run each.
3. No 059g/059h code changes until the instruments report; all
   other steps are device-accepted.

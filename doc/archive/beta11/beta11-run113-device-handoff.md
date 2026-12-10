# Device handoff: 059g gate slots + boot-stable identity (run 47647656927)

## Build

Scoped CI 47647656927 (commit `5ff7573`), all 4 jobs PASS. Install from
the run page (sandbox cannot fetch the blobs):

- `Kobalt-ru-beta11-reader-library-qt5` (6984044B) — small overlay,
  preferred when Bootstrap is compatible;
- `Kobalt-ru-beta11-candidate-qt5-UNVERIFIED` (48473295B) — full
  candidate if the overlay does not apply.

Runtime carries 059g on top of 059f: per-book fingerprint slots (16,
path-hashed, legacy migration + newest-16 prune, v2 record
`KFB2FP02`) and boot-stable record identity (size/mtime/ctime, no
dev/ino). Same fail-closed gate, same hash-verified reads. Coarse-FS
mtime trust change is user-agreed.

## Checks (both must pass)

1. **No eviction across books.** Cold-open the large FB2 (full hash
   once, warms its slot), then open the small FB2, then reopen the
   large FB2. Expected: large reopen `fingerprint_reused=true` with a
   small `directory_ms` — the small book must not evict the large
   book's record (059f single slot failed exactly here).
2. **Survives reboot.** Reboot, then open the large FB2. Expected:
   `reused=true`, small `directory_ms` — the record must match across
   the mount-instance change (059f ino/dev identity failed exactly
   here). The invisible preload hash may warm the gate first; either
   way no visible full hash on the GUI open.

## Diagnostics to export

One `diagnostics*.zip` covering the sequence (open order + reboot
marker + `fingerprint_reused`/`directory_ms` per open). Preserve the
uploaded bytes under `external/reports/`.

## Explicitly not covered

Edit-then-reopen re-hash, About screenshot, small-book smoke beyond
the gate fields, and the P1/P2 recount investigation
(`doc/reports/beta11-fb2-recount-rootcause.md`) — that track needs a
separate instrumented build plus a device `.cache` dump.

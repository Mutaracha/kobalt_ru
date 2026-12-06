# Identity-gated fingerprint reuse (059f)

## Observation

The 059e device split decided I/O vs CPU: ~97% of the 11-13s directory time
is SHA-256 over the 203MiB file ([triage](beta11-fb2-device-57c7925.md)).
That single full-content hash runs on every open — 059b already removed the
duplicate re-hash, so there is nothing left to share. The fork's standing
position ("a cache hit still hashes all bytes") made every warm open pay the
full CPU cost again.

## Remedy

Layer 059f reuses the fingerprint when a checksummed record proves this exact
file generation was hashed before, and fails closed to a full hash on any
doubt. No cache, schema or routing change beyond one new disposable record:

- Record: `<documentCachePath>.fb2-fingerprint`, fixed 168 bytes —
  magic `KFB2FP01`, size u64le, identity 7x s64le, fingerprint 64-hex,
  trailing SHA-256 over the payload. Written atomically (`QSaveFile`) after
  every full raw-FB2 hash, best-effort: a lost write only costs the next
  opening its skip. Fixed size bounds every read; the checksum authenticates
  the disposable bytes, mirroring the index-sidecar discipline.
- Gate: `inspectFb2` stats the file (`fileIdentity`) before hashing. A hit —
  magic, size, all seven identity values, 64-hex shape and checksum — adopts
  the stored fingerprint, restores the virtual resource, binds the identity
  for the 059b downstream skip, zeroes the split and reports
  `fingerprintReused`. A miss (missing/corrupt/mismatched record, empty path,
  buffer, archive, non-Unix) hashes exactly as before and rewrites the
  record. Single-slot semantics shared with `.fb2-index`: switching books
  costs one transitional hash.
- Trust: the adopted fingerprint still keys every cache lookup (index load,
  saved-state match, covers, annotations); the binary layer re-checks the
  identity on its own descriptor; every content read stays SHA-verified
  against the index. The residual — a modification with identical
  `{dev, ino, size, mtime-ns, ctime-ns}`, near-impossible except on
  coarse-timestamp filesystems — therefore fails loudly (`Changed`), never
  silently.
- Wiring: `inspectSource` passes the record path; GUI and preload opens both
  set `documentCachePath` on Kobo, so a background preload warms the gate
  for the foreground open. Empty path (desktop default) keeps full
  verification. `opening-phases` gains `fingerprint_reused` for device proof.
- Folded in: the agreed RU credit `about.by_author` = "Nico Verbruggen"
  (agreed 2026-12-05); EN upstream untouched.

## Tests

`model.local-resources` (runs in beta11 CI) gains a gate block on real
temporary files — cold hashes and writes the record, warm reuses with a zero
split and a restored virtual resource, an edited file re-hashes, a corrupt
record fails closed then heals, and no record path keeps the full hash. No
timing dependence, fully deterministic. The `approvedBeta11Copy` assert takes
the new RU credit. No UI change, so the desktop suite is untouched and the
gallery unchanged.

## Validation

Native/Qt5 CI pending. Device follow-up: first open hashes and writes
(`fingerprint_reused=false`), second open skips (`fingerprint_reused=true`,
small `directory_ms`); an edited book hashes again. Small-book smoke still
to collect; no reduced-book substitute; host timings remain non-evidence.

## Follow-ups (paths changed since)

- 059g: per-book slots (16, path-hashed) plus boot-stable record identity
  (size/mtime/ctime, no dev/ino); record format v2 `KFB2FP02`. Same gate.
- 059h: both sidecars moved inside the document cache directory
  (`<dir>/fb2-fingerprint-<hex>`, `<dir>/fb2-index-<hex>`, the latter
  fingerprint-keyed and bounded to 4); legacy siblings swept once; both
  cache-clear settings remove them (`fb2_removed` in `document-cache-evicted`).
  The `<documentCachePath>.fb2-*` sibling paths above are 059f history.

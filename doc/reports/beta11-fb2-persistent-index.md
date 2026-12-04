# Large FB2: persistent binary metadata and resource decoder

## Corrected lifecycle

User clarified that closing the book closes Kobalt. Process-local layer057 was
therefore not the right optimization for normal reopening. Layer058 removes its
static memo completely and supersedes that implementation. No device speedup or
acceptance is claimed for057; its same-process proposal is obsolete.

## Implemented candidate

- Keep one disposable disk metadata file, `<documentCachePath>.fb2-index`, beside
  (not inside) Blaze's cache, which removes foreign files. It contains separated
  structure and binary IDs/types/ranges/decoded sizes/hashes, not image payloads.
  Accounted metadata <=2MiB; entire encoded file <=4MiB. This is one entry per
  configured cache root, not one ever-growing file per book. The source is never
  rewritten. No book/settings/bookmark/database schema or DOM cache version bump.
- Atomic QSaveFile replacement; bounded explicit length/count/range validation,
  fixed stream/schema version, SHA256 envelope checksum, UTF8/structure XML checks.
  Source length/key/version must agree. Missing/corrupt/oversized/unsupported cache
  falls back to the source parser; cache write failure does not prevent reading.
- A fresh BinaryDocument under its new lease opens a new descriptor, hashes the
  entire source on a metadata hit, and checks descriptor/path identity afterwards.
  A checksum is corruption detection, not authentication against an attacker who
  controls the profile. Like existing disposable DOM caches this is local app
  cache data, not a new trusted book input. Live image bytes retain their original
  per-resource SHA and generation checks. Revoked/cancelled access never revives.
- Prepare cache-aware binary access before OpeningJob's readability probe. That
  probe previously constructed the index before EngineDocument was configured:
  merely passing a cache directory later would not have enabled persistent reuse.
- Optimize Decoder output: one pre-sized bounded output buffer per input block
  with direct writes, rather than up to three QByteArray appends/detach/size
  operations per base64 quartet. Applies to cold index construction and lazy image
  decode, preserving strict syntax, limits, per-image hashes and cancellation at
  input-block boundaries. No whole encoded image or source Unicode copy added.

Resource/index setup now has its own fb2-binary-index elapsed_ms diagnostic and
metadata_reused means disk metadata reuse. Because preparation precedes the
resource readability transfer, do not compare only resource request_ms with the
old37.7s: compare the new index event plus total opening time.

## Boundaries and next optimization

A new Kobalt process can reuse the disk metadata. It still scans the entire
source for SHA; stat-only shortcuts are not used. Duplicate Publication full
fingerprints and remaining full-file IO have NOT been eliminated in this change.
Merging those inspections with resource preparation needs a common authorized
source-generation contract, not copying an unverified caller hash. Do not claim
instant opening or a device timing improvement before remeasurement.

The sidecar is independently disposable; removing it only forces a cold rebuild.
Removing the parsed cache directory alone leaves the sibling sidecar in place;
full cache cleanup should include both. Checksums/schema changes invalidate only
this file, not user data. No artwork/font/layout/UI changes.

## Validation (pending native/Qt5)

Local12-layer SHA/export source/test parity PASS,19 beta11 tooling and6 script
unit tests PASS; no local Qt/CMake/Docker SDK. Native/Qt5 CI pending. Tests include
actual subprocess reuse after parent creation (no shared memory), corruption and
recomputed-checksum malformed headers/lengths/trailing data, stale same-length
source rejection on the cache-hit path, changed-key replacement, cancellation,
revocation, oversized metadata, and unwritable cache fallback. Engine regression
requires a persistent index hit on second open plus existing pages/position/cover
and close/checkpoint checks. Original opt-in checks exact unchanged resource totals,
structure/IDs and warm lazy bytes; cold/warm host measurements are exposed as CI
annotations with pipefail to preserve test failure status.

Device retest must close Kobalt and start it again with the same original. Compare
fb2-binary-index metadata_reused/elapsed_ms and opening total, confirm model cache,
position/cover/TOC/images and cancellation. First open under058 creates the sidecar;
second launch should reuse it. Existing profile backup contract still applies.

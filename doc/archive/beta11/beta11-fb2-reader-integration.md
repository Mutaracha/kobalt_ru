# B11-LARGE-FB2: reader integration and native evidence

## Current result

**Implementation and scoped native/Qt5 CI verified; device acceptance partial.**

Device upload3460536 confirms opening, cover and background counting, but exposes
slow cold/reopening and a close/cancel/cache-save lifecycle mismatch. See the
[current device review](beta11-large-fb2-device-3460536.md). The host evidence
below is historical validation, not a claim that device reopening is fixed.

- Runtime source: `6159b5e707ff61ae155082ea9d570b04ee369ded`, build **100096**.
- [CI47421503215](https://github.com/Mutaracha/kobalt_ru/actions/runs/47421503215):
  all four jobs PASS (audit, updater safety, Linux/native, Qt5/package).
- Native original input: unchanged212896551-byte FB2 reconstructed from the seven
  uploaded ZIP parts. No reencoding, payload removal or reduced substitute.

| Original reader probe (Linux, not Kobo) | Result |
|---|---:|
| Pages | 1728 |
| TOC entries | 55 |
| Inspection | 1185ms |
| Total including inspection | 11452ms |
| Process peak RSS, getrusage | 75172KiB (~73.4MiB) |

The real Publication/localResourceFactory/EngineDocument path opened the original,
required a cover and TOC, and rendered first/middle/last page samples. Index checks
also passed on all188 resource payloads, with sampled lazy reads. This is not
exhaustive original-page pixel/readability validation, target timing, Nickel's
combined memory footprint or a guarantee against out-of-memory on Kobo.

## Device package

Primary, with the previously compatible Bootstrap/resources already installed:
[reader-library overlay, 6,955,041 bytes](https://github.com/Mutaracha/kobalt_ru/actions/runs/47421503215/artifacts/15889730648).
Artifact `Kobalt-ru-beta11-reader-library-qt5`; not a standalone installer.
This change is reader/engine code inside kobalt.so, with no asset/Bootstrap update.

For initial installation or incompatible installed Bootstrap/resources only:
[full Qt5 candidate, 48,445,030 bytes](https://github.com/Mutaracha/kobalt_ru/actions/runs/47421503215/artifacts/15889176173).
Both packages are device-unverified. Follow the existing profile backup/rollback
contract; no saved-data schema, settings, bookmarks or engine cache version changed.

## Implementation

New ordered layer055 follows the original engine/session layers;060 registers
BinaryDocument for desktop builds. Kobo's recursive application glob includes it.
020 retains the independently testable BinaryIndex. The external draft is
historical evidence, not an additional runtime input.

File-backed raw FB2 above32MiB selects projected XML plus lazy binary access;
KOBALT_FB2_BINARY=1 forces this path for small native fixtures. Raw file recognition
rises to256MiB; in-memory64MiB, EPUB and global resource budgets stay unchanged.
This is a bounded supported subset, not blanket256MiB FB2 support: UTF-8,
no DTD/entities,64KiB tokens,16MiB structure/resource,4096 resources and16384 ranges.

BinaryDocument owns an authorized QFile and SourceLease on the engine worker.
Index construction verifies the inspection SHA and opening cancellation. Later
reads check lease and descriptor/path identity (device/inode/size/ns mtime/ctime),
decode one resource and verify its indexed SHA. Poisoned access permanently closes
the file and clears decoded bytes. Public BinaryIndex reads retain full source
rehashing; only the private BinaryDocument friend skips that redundant pass.
Identity guards detect ordinary edits/replacement; they are **not an immutable
snapshot/race-proof guarantee against concurrent writers**.

Read-only streams retain access and offsets, never separate decoded payloads.
They share a16MiB QCache; this cap is not a total bitmap/renderer/DOM/RSS bound.
The DOM resolver is a separate fourth LVDocView::LoadDocument argument (third
remains EPUB-only), installed inside ParseDocument before cold/warm cover probes.
Original #id links/binary shells are preserved. Bounded previews retain the same
access while omitting binary shells from their serialized text. No pixel reencoding,
font/style change, EPUB resolver change or prefix/three-turn/quiet tuning.

A disposable-cache checksum suffix separates projected XML caches from ordinary
DOM caches containing full base64. No engine cache-version bump. Suspended-source
rebind is refused for a live separated EngineDocument: reopen with fresh access
rather than resurrecting a revoked endpoint. ResourceCache fresh/rebind callback
ownership is covered independently.

## Verified tests and reproduction

The native fb2-engine suite passed:
- ordinary/separated page count, excerpts, cover and every fixture page's pixels;
- body-image fixture, body-anchor preview and retained #id stream;
- read/end-relative seek, bounded cache and permanent cancellation;
- same-size mutation, old-fingerprint refusal, fresh/rebind generation ownership;
- rejection of ordinary parsed cache, separated-cache reuse, cover and position
  restoration after reopening.

The early QtCore index target passed generated66MiB indexing plus BinaryDocument
reads across all11 resources,16MiB cache bounds, eviction/reread, mid-index cancel
and revoked-cache denial. Existing scoped lifecycle/comics/notes/font/settings/
standby and related workflow regressions also passed. This is not an all-variant
release evaluation or physical device acceptance.

Local SHA-checked export of nine layers from pristine upstream9f74370 matches
reviewed src, both changed tests and desktop CMake byte-for-byte.19 beta11 and6
source/workflow Python tests passed. No local Qt/CMake/Docker SDK; native evidence
comes from CI. Opt-in marker/input prepares the original; KOBALT_LARGE_FB2_READER
selects the actual-reader probe. Its300s timeout fails CI. Measurements are now
published as check notices and in the job summary even on success.

Earlier failed gates were resolved, not ignored: e97ee1fe exposed a cached missing
cover (fixed by attaching access before ParseDocument's probe);0662eb58 exposed a
preview test invoked on the cover instead of body text; e3ff72a6 exposed a128KiB
padding comment exceeding the documented64KiB token bound (fixture now3×32KiB).
The final complete gate above supersedes those partial runs.

## Still unrun: target acceptance

On Kobo, use the unchanged original and verify readable pages, pictures and
chapter navigation; reopen at a saved middle position; cancel and reopen without
stale access or position loss; measure device/process memory through opening and
image navigation. Host RSS and successful packaging do not close those checks.
Previously accepted notes/sleep behavior remains accepted; expand it only for a
newly reproduced regression. Do not require unavailable fullscreen sleep captures.

# B11-LARGE-FB2: reader integration candidate

## Implementation and validation boundary

New ordered layer055 follows the existing engine/session layers;060 registers
BinaryDocument in desktop builds (Kobo already uses recursive application globs).
This keeps020's standalone BinaryIndex and its historical CI evidence distinct.
The previous external draft remains historical, not a runtime input.

Local raw FB2 above32MiB now selects separated XML and lazy binary access. Only
file-backed raw FB2 recognition increases to256MiB; in-memory inspection retains
64MiB and EPUB/resource budgets are unchanged. The internal force environment
variable KOBALT_FB2_BINARY=1 exercises the path with small native fixtures.
Production callers pass the inspection fingerprint. A missing fingerprint fails
closed for separated mode instead of authorizing a newly discovered file.

BinaryDocument owns the opened QFile and SourceLease on the engine worker. Index
build checks the inspection SHA and opening cancellation callback. Later reads
check lease revocation and descriptor/path identity (device, inode, size, nanosecond
mtime/ctime), decode one resource and verify its indexed SHA. Poisoned access
closes the file and clears decoded bytes permanently. Public BinaryIndex reads
still rehash the supplied source; only its private BinaryDocument friend skips
that redundant whole-book pass. This detects ordinary edits/replacement, **not
an immutable snapshot/race-proof guarantee against concurrent writers**.

Streams retain document access plus offsets, not independent decoded payloads.
All share a16MiB decoded QCache. The cap does not bound bitmap/renderer/DOM RSS.
The runtime-only DOM resolver is supplied to LVDocView::LoadDocument as a
separate fourth argument (third remains EPUB-only). ParseDocument installs it
before cold/warm cover probes; installing only after LoadDocument is too late
because NodeImageProxy caches a missing cover as invalid. Original href IDs and binary shells are preserved; bounded FB2
preview retains access even though its serialization omits binary shells. EPUB
resolver behavior and cache versions are unchanged. The disposable cache checksum
adds an external-binary suffix so the separated reader cannot reuse an ordinary
parsed DOM containing full base64 payloads; user data and settings are untouched. Suspended-source rebind is
refused for a live separated EngineDocument; a fresh reader is required.

## Checks added (repeat native execution pending)

The existing fb2-engine test now compares ordinary/separated page count, excerpts,
page images and cover pixels; exercises preview, end-relative seek and permanent
cancel. Further assertions cover same-size mutation, old fingerprint refusal,
cache fresh/rebind generation ownership, parsed-cache reuse, cover and position
restoration. Compile/test failures are blockers, not device acceptance.

Explicit original-book CI uses the unchanged seven ZIP parts and opens the
212896551-byte file via Publication + localResourceFactory + EngineDocument.
It requires pages, TOC, cover and renders first/middle/last samples. It prints
inspection/total time and process getrusage peak RSS (Linux KiB; other Unix
platform units differ). This is host evidence, not Kobo memory safety, exhaustive
image validation or target readability. A300s timeout fails the gate.

## Local evidence

Nine layers applied in order from pristine pinned upstream9f74370, with every
manifest SHA checked. Exported src tree, desktop CMake and fb2-engine test match
the reviewed runtime byte-for-byte.19 beta11 and6 source/workflow tests passed.
Qt/CMake/Docker are unavailable locally; no new native result yet.

The last successful run47411763804 is **index-only**, not evidence for layer055.
Next: new native/Qt5 CI, inspect original reader/RSS result, then target opening,
images/chapters, saved position, cancellation/reopen and memory validation.

## First integration CI and correction

[CI47417455775](https://github.com/Mutaracha/kobalt_ru/actions/runs/47417455775),
source e97ee1fe0d68d4e20ff0224d222607853a956a60:
- audit/updater gates and Qt5 compile/package PASS;
- native original reader probe PASS:1727 pages,55 chapters,1189ms inspection,
  11455ms total, peak RSS73880KiB (about72.15MiB) on Linux;
- the full native gate FAILS on the small fixture pagination comparison.
  The early cover probe ran before resolver attachment and cached a missing
  cover; the fix moves attachment inside ParseDocument, before cold/warm probes.
  This explanation still needs the repeat parity test to confirm it.

The original reader measurement predates that cover-cache correction and does
not prove original-cover visual parity or target safety. Repeat CI includes the
correction, cache-key isolation, an ordinary-cache rejection assertion and early
QtCore tests reading all11 generated resources through the16MiB cache, rereading
an evicted resource, mid-index cancellation and revoked-cache denial.

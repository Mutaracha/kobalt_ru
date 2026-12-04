# Reader integration draft — not a shipped fix

Base: full ordered beta11 runtime at repository source
`0b00cac19984a06bfd94efbf4e6aaa481128251e` (upstream9f74370).
Apply `reader-integration-draft.patch` to the exported runtime, not this fork's
repository root. `git apply --check` against the saved base export passed.
The canonical series is deliberately unchanged at this review boundary.

Implemented draft: local separated raw FB2 selection above32MiB (or forced test
mode),256MiB raw recognition ceiling, BinaryDocument owning authorized QFile and
lease, descriptor/path identity guards, shared16MiB decoded cache, read-only seek
streams and a runtime-only DOM binary resolver. Preview retains the same access;
its bounded serialization need not include binary shells. No reencoding, EPUB
policy or saved-data/cache version change.

New native assertions compare ordinary and separated fixture pagination, text,
page pixels and cover pixels, exercise preview, end-relative seek, cache bound
and permanent cancellation. These assertions have **not run**. No Qt SDK/CMake
is available locally; no compile, target opening or measured RSS claim follows.
The previous successful CI47411763804 covers the index-only implementation.

Review still required before canonical integration:
- source mutation/replacement, fresh/rebind and saved-cache/reopen tests;
- endpoint fingerprint availability at every direct factory caller;
- interruption propagation while indexing, not just SourceLease revocation;
- old parsed-cache attachment and image dimensions before layout;
- actual original-book reader open, page/cover/image/TOC and memory evidence.

The fd/path timestamps detect ordinary generation changes; they are not an
immutable snapshot or a race-proof defense against concurrent writers. The16MiB
limit bounds encoded-resource decoding cache, not total renderer/bitmap RSS.

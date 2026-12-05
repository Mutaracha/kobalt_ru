# Standard loader restored, split in milliseconds (059e)

## Observation

Layer 059d failed its device check on all three goals
([triage](beta11-fb2-device-9e84d08.md)): the read/hash split logged zero
because of a milliseconds/nanoseconds unit bug, the verifying caption never
reached the screen (dropped on the deferred-controls path, then latched and
overwritten by the 4s slow-open timer), and the log channel cannot carry
intermediate Content percents by pre-existing design. Decision: restore the
standard loader behavior, keep only the diagnostic split — fixed to
milliseconds — that decides the I/O-vs-CPU next step.

## Remedy

Layer 059e, no cache/schema/routing change; the only behavior change is back
to the pre-059d loader:

- The `opening.verifying` strings (EN/RU), `ReaderOpeningView::setStageText`
  (interface, dialog, view override) and the coordinator's caption latch plus
  first-Content send are removed. The hint again shows only
  preparing/may-take-a-while/reopening/fallback, and the bar follows the
  standard stage mapping with the Content window untouched.
- The `Publication::inspect`/`inspectFb2` progress callback and the
  `OpeningJob` Content lambda are removed. `inspectSource` again reports
  Content once at 100 (the pre-existing legacy-hash loop keeps its own
  reports); the worker-to-GUI marshalled path itself is untouched.
- The split accumulates `QElapsedTimer::nsecsElapsed()` per chunk and
  divides once by 1e6. Summing per-chunk `restart()` milliseconds would
  truncate every fast chunk to zero (caught by CI on the fast Linux runner,
  where 4MiB hashed to a zero split); nanosecond accumulation keeps both
  the CI assert and slow-device precision. Getters, fields, reset and the
  `opening-phases` read/hash fields stay as 059d added them.

## Tests

`model.local-resources` (runs in beta11 CI) inspects a 4MiB in-memory FB2
and asserts `read + hash > 0`: no host hashes that in under a millisecond,
so the units assert is deterministic without any timing threshold. A failed
inspection still clears the split. The desktop `loadingScreens` caption
asserts are removed with the caption; no captures change, so the gallery is
unchanged. UI coverage runs in the full suite, not beta11 CI.

## Validation

Scoped CI47556562943 (run110, 57c7925) all-4 PASS. Device follow-up on the
next log: nonzero
`directory_read_ms`/`directory_hash_ms` deciding I/O vs CPU, and the standard
loader texts during the check. No reduced-book substitute; host timings
remain non-evidence.

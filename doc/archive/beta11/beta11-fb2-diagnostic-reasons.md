# FB2 triage diagnostics: canonical error codes and recent-book reasons (059c)

## Observation

Device log4316077 (runtime d2e1349, RU locale) closes the original twice with
two unexplained warnings, both also present on the older3bdb6d4e runtime and
on small books:

- `nickel-recent-book` with `saved:false`, no cause. The first close logs no
  such event (success is silent); the second close does, seconds after
  power/standby activity and a slow `nickel-progress-write`.
- `native-export-end` with `failed:true, error_code:unknown`, followed by
  `native-save` with `result:time-only, mapping_failed:true,
  mapping_error_code:unknown`. Local position is retained; only the native
  mapping is missing.

## Confirmed mechanism

`diagnosticErrorCode` (`src/support/diagnostics.cpp`) resolves the reason
against the English string table only, while `strings::get` returns the
active UI language. On a Russian device no `error.*` text ever matches, so
every `error_code`/`mapping_error_code` becomes `unknown`. The underlying
FB2 time-only save is the designed fallback (Nickel has no native FB2
position); only the cause label was lost.

`NativeProgress::markRecent` (both Nickel adapters) collapses two distinct
failures into one `saved:false`: an unusable database connection
(`!wait.ready()`, the call is skipped) and a refusal from Nickel's
`makeRecentBookActivity` (the call ran and returned false).

## Remedy

Layer059c, diagnostics only, no behavior change: the same Nickel calls in
the same order, the same silent success and early returns.

- `diagnosticErrorCode` also compares against `strings::get(entry.key)`,
  i.e. the localized copy. The exact-match privacy rule is unchanged:
  anything outside the catalog (paths, free text) still resolves to
  `unknown`. This fixes every `error_code`/`mapping_error_code` producer at
  once (`native-export-end`, `native-save`, opening, transfer).
- The `nickel-recent-book` warning gains `reason`: `busy` when the database
  lends no connection (call skipped), `rejected` when Nickel refuses the
  call. No new user-visible strings; the codes are ASCII log fields.
- Tests: `model.strings-locale` asserts canonical-key resolution in both
  locales plus `unknown` for path-carrying and arbitrary text (runs in
  beta11 CI); `model.diagnostics` mirrors it; `pewter.progress` drives the
  busy and rejected paths through two new fake options (`connectionFails`,
  `recentFails`) and asserts the silent success path stays silent.

## Validation

Native/Qt5 CI pending. Device follow-up: the next log should show canonical
`error.*` codes instead of `unknown` and a `reason` on any
`nickel-recent-book` warning. The separated-preload and original-navigation
acceptance items are unaffected and stay open.

# Device validation: automatic standby versus requested sleep

Current task: closed by explicit user confirmation after source53cd563b test;
the issue no longer reproduces. These instructions are retained for future
regression investigations, not an outstanding mandatory rerun. See the current
plan and the report's acceptance addendum.

Keep the two cases separate. Compilation is not device acceptance.

## Automatic path (current target)

1. Record the runtime and that this is the automatic-only run.
2. Start a sufficiently long opening/preload/Full document operation.
3. Do not press power, close a sleep cover, or explicitly request sleep during
   the measured interval. Record any such action if it does occur.
4. Allow the normal idle standby timer to query the hook. Short jobs can finish
   before the query: that is an inconclusive overlap test, not a failure.
5. Preserve both event files, session metadata and the companion hook log.

Pass evidence for the observed interval: standby request while engine work is
running and unparked; Kobalt checked and returned `engine`/false; chained
answer remains false; no kernel suspend during that work. After completion,
`idle`/true is expected, not a regression. Match boot epochs as well as
timestamps. (Before beta12 the same answer was logged as `engine-busy`; see the
vocabulary below.)

## Explicit sleep control (separate run)

Record the exact action and time before requesting power-button/cover/UI sleep.
Check safe save/parking, sleep view and successful wake/continuation. Do not
require the automatic busy veto to suppress a deliberate user sleep workflow.
A task interval spanning sleep is not by itself proof that active work ran while
suspended: examine pause/park/drain and the lifecycle chain.

## Attribution limits

canSuspend, caller=nickel, caller=Kobrowse, Qt input type and kernel suspend are
not requester-origin fields. aboutToSleep identifies a workflow, not necessarily
user intent. If no reliable source marker or recorded test action exists, label
the origin unknown. Do not infer manual from a nearby touch or automatic from
silence alone. See ../reports/beta11-automatic-standby-5e0008e.md for the observed
source53cd563b veto and the remaining limits of the evidence.

## Reason vocabulary (beta12 is canonical)

beta12 keeps the upstream restructure of the standby gate
(`standbyBlocker()` + `canSuspend(bool)`,
`src/hosts/kobo/common/native_lifecycle.cpp`), so the strings recorded by the
fork hook `recordSuspendDecision` are the upstream ones. Gate conditions are
unchanged; only the names differ from the beta11 logs. When analysing older
archives, apply this mapping instead of expecting the old words.

| Canonical reason | Produced by | beta11 name it replaced |
|---|---|---|
| `engine` | engine activity not quiescent | `engine-busy` |
| `book-opening` | opening/preload work pending (and not parked) | `opening`, part of `opening-drain` |
| `storage-drain` | storage drain without opening work | `draining`, part of `opening-drain` |
| `sleep-view` | sleep-screen capture in flight | `sleep-view-check` |
| `shutdown` | power-off requested | `powering-off` |
| `idle` | nothing blocks; `canSuspend` returns true | `no-lifecycle` (null reason) |
| `nickel` | Nickel itself disallowed standby (`canSuspend(false)`) | same intent |
| `recent-touch` | reader visible and touch still settling | new upstream reason |
| `scenario` | `awakeHeld` scenario hold | new upstream reason |
| `sleep-snapshot` | sleep snapshot storage work | new upstream reason |
| `sleep-save` | low-battery save before sleep | new upstream reason |
| `usb` | USB transfer pending | new upstream reason |
| `sleep-fonts` | interface fonts still loading (`sleepWorkBlocker`) | near `reader-pending` |
| `network-sync` | KOSync request in flight (`sleepWorkBlocker`) | near `reader-pending` |
| `reader-save` | reader's storage save pending (`sleepWorkBlocker`) | `reader-pending` |

The same strings travel to telemetry as `reason` (and `suspend_allowed`) in the
standby diagnostics events, so a grep for the beta11 words in a beta12 archive
legitimately finds nothing. `doc/fork-decisions.md` and the beta11 documents keep
the old words as historical records; this table is the canon.

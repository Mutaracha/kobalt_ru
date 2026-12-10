# Separate historical errors — not the large-FB2 device run

Inputs are user-designated unrelated incidents. None is from6159b5e7's tested
large-book session. Do not claim those crashes were reproduced by that test or
fixed by its index separation.

## December4 attachment: externally delivered signal

`external/reports/crash-20261204/crash-20261204-184931-215.log`:
- source53cd563b48a11aa4d43e90ba0844a20e1868a026, pid/thread215;
- reported time2026-12-04 18:49:31, SIGSEGV11, code0, sender_pid1504, sender_uid0;
- interrupted PC libz.so.1.2.4+0x27b8; LR is a heap-looking address, not a reliable
  unwound caller. Stack list is explicitly return-address **candidates**, not a
  verified backtrace; many words resemble payload/text and can accidentally fall
  into mapped code ranges.

On Linux code0 is SI_USER: the signal was sent by a process, not reported as a
synchronous page fault at the recorded PC. This does **not** prove a libz defect,
Kobalt stack corruption, or a Kobrowse defect. A watchdog/freeze escalation is a
possibility, but the identity/action of pid1504 is absent. Need sender/watchdog
records or a proper matching-binary unwind to resolve it.

Last resource sample: monotonic167720ms versus report190075ms (~22.355s stale),
RSS119428KiB, peak128412KiB, MemAvailable348620KiB,47 FDs, memory_pressure=false.
It supplies no contemporaneous proof of OOM, nor a guarantee of memory state at
signal delivery. Adjacent libkobrowse addresses in a raw stack scan are not fault
ownership evidence.

## December2 repository logs

`external/reports/crash-20261202/crash-20261202-125145-212.log`:
source d34896a9c34bbfe627002011d38b61ea0a528882, pid212, SIGABRT6/code-6,
sender_pid212. This is self-directed abort (SI_TKILL), not evidence of a failed
FB2 image decode. Recent events include native-save/reading-session-stop. PC/LR
are libc; without a verified unwind/abort message, allocator assertion versus
another explicit abort cannot be resolved. Last sample has memory_pressure=false.

`crash-20261202-155646-211.log`: source4d1290f2be97d68ad9acf3c8cb8e3f0a2e704ea0,
pid211, SIGSEGV/code2 (SEGV_ACCERR), fault address0x3000b. PC is recorded in
QtCore+0x20c92c; LR+0x210a9d. The supplied `stack_00.log` contains a matching
saved main-thread context (SP0x7ea341f8, QObject destructor, QTimer destructor,
same temporary kobalt module path). This points to timer/QObject teardown as
an investigation area around native-save/closing, not a proven offending owner.

`stack_00.log` itself is labeled Failure reason: Freeze with a later timestamp,
and an outer code0 signal in a QProcessManager/select context. It also shows
nested Nickel exception handling/abort/allocation frames. These are not all
independent application faults. The shared context strongly suggests a relation
to the preceding Qt destructor record, but inconsistent wall times are retained
as-is; do not assert identical event time or count them automatically as two
independent crashes. Library names/nearest exported symbols from stripped
modules do not by themselves prove ABI mixing or identify internal Kobalt lines.

## Outcome

Separate unresolved historical incidents, not a reason to revoke current book
opening acceptance. For a code fix: obtain exact matching symbolized binaries
and unwind the Qt destructor/ownership path; correlate the external signal with
its sender and watchdog records. No speculative libz, timer or sleep patch was
made. No automatic CI is needed for preserving/reviewing these logs.

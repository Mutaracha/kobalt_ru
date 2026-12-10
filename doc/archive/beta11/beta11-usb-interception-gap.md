# Defect: Kobalt input-interception gap after USB disconnect

Status: **documented, not fixed** (fix deferred by decision, 2026-12-07).
Workaround in place: user procedure (see "Workaround").
Related verdict: `doc/reports/beta11-run118-device-verdict.md`.
Device dump: commit `c63ccdc` (`external/reports/e1846aa/dump.zip`,
`external/reports/e1846aa/stack_00.log`).

## Summary

After a USB disconnect/reconnect, Kobalt tears down and re-arms its input
interception. During the re-init window the interception is not active, so a tap
reaches native nickel. If that tap opens the 203 MB book
("Техногенные катастрофы I") in nickel, nickel's native pipeline reads the whole
file into memory (`QIODevice::readAll`) and dies with `bad_alloc` → SIGABRT →
device reboot. Kobalt's own reading pipeline is unaffected and handles the same
book fine (binary index + streaming).

This is a **native nickel crash**, not a Kobalt reader bug. Kobalt cannot change
nickel's `readAll`; the only levers are (a) keeping interception up so the tap
never reaches nickel, and (b) procedure.

## Interception mechanism

Kobalt intercepts book opens by patching nickel's
`AbstractReadingViewMixin::showReader` via NickelHook (dlhook), redirecting
supported publications to `kobalt_show_reader`. Evidence from `stack_00.log`
(device-local time, boot3 init):

```
Dec  7 22:43:40 nickel: (Kobalt) (NickelHook) info: nh_hook: setting hook on ('libnickel.so.1.0.0', '_ZN24AbstractReadingViewMixin10showReaderERK6VolumeRK7QVectorI10ContentKeyEP25AbstractLibraryControllerIS0_ERK8Bookmark') to (self, 'kobalt_show_reader') (desc: Open supported pu
Dec  7 22:43:40 nickel: (Kobalt) (NickelHook) ... dlhook: info: found symbol _ZN24AbstractReadingViewMixin10showReaderERK6VolumeRK7QVectorI10ContentKeyEP25AbstractLibraryControllerIS0_ERK8Bookmark (gotoff=0x16c54bc [mapped=0x76bcd4bc])
Dec  7 22:43:40 nickel: (Kobalt) (NickelHook) ... dlhook: info: successfully patched symbol _ZN24AbstractReadingViewMixin10showReaderERK6VolumeRK7QVectorI10ContentKeyEP25AbstractLibraryControllerIS0_ERK8Bookmark (orig=0x7604f0cd, new=0x6d9189b9)
Dec  7 22:43:40 nickel: (Kobalt) (NickelHook) ... info: redirected ('libnickel.so.1.0.0'=0x76f9aad0, '_ZN24AbstractReadingViewMixin10showReaderERK6VolumeRK7QVectorI10ContentKeyEP25AbstractLibraryControllerIS0_ERK8Bookmark'=0x7604f0cd) to (self=0x1e68020, 'kobalt_show_reader'=0x6
```

When the hook is not patched (post-USB re-init gap), `showReader` runs natively.

## Failure sequence (2026-12-07, boot3, pid 215)

All times UTC. Device-local = UTC+3.

1. **USB disconnect/reconnect** — storage released, handed off, re-mounted:

```
19:45:01.758  usb-release-start
19:45:01.776  usb-release-complete
19:45:04.514  usb-handoff
19:45:16.667  usb-storage-ready
```

2. **Kobalt re-init** — interception being re-armed (`startup-opener` at 19:45:26,
   assets hashing in progress). The `showReader` hook is not yet re-patched.

3. **User tap during the gap** — 75 raw input reads in ~1 s, **0 processed**
   input-events (Kobalt not yet intercepting; main thread in re-init):

```
19:45:26.135  input-acquired
19:45:26.135  input-driver-read
19:45:26.135  input-acquired
19:45:26.136  input-driver-read
... (75 raw reads total, 0 input-event processed)
```

4. **Tap reaches native nickel** — `showReader` runs unpatched, nickel opens the
   203 MB book with its own pipeline. Memory climbs: free 243096 → 31092 KiB,
   rss 131412 → 240264 KiB (+106 MB in 16 s).

5. **Crash** — `stack_00.log`, 19:45:38 UTC (22:45:38 device-local):

```
OH THE HUMANITY!
Timestamp: 2026-12-07T22:45:38
Product: io
Revision: 62e464b3df8328c31889d606e3bd683f849bef1b
Software Version: 4.38.23852
Failure reason: Crash
Process: /usr/local/Kobo/nickel
pid: 215, tid: 215 (nickel)
signal 6 (SIGABRT), code -6 (?), fault addr --------
    #00 sp: 0x7e904548 ip: 0x717e4d90  /lib/libc-2.11.1.so: gsignal+0x38
    #01 sp: 0x7e904550 ip: 0x717e62ec  /lib/libc-2.11.1.so: abort+0xf8
    #02 sp: 0x7e904670 ip: 0x00020db9  /usr/local/Kobo/nickel: _Z16handle_exceptionv+0x38
    #03 sp: 0x7e904698 ip: 0x71a001f0  /lib/libstdc++.so.6.0.12: _ZSt17rethrow_exceptionNSt15__exception_ptr13exception_ptrE+0xc8
    #04 sp: 0x7e9046a0 ip: 0x71a00278  /lib/libstdc++.so.6.0.12: _ZSt9terminatev+0x10
    #05 sp: 0x7e9046a8 ip: 0x71a005a0  /lib/libstdc++.so.6.0.12: __cxa_throw+0xa0
    #06 sp: 0x7e9046c0 ip: 0x729a34e1  /usr/local/Trolltech/QtEmbedded-4.6.2-arm/lib/libQtCore.so.4.6.2: _Z9qBadAllocv+0x24
    #07 sp: 0x7e9046d0 ip: 0x729b4b37  /usr/local/Trolltech/QtEmbedded-4.6.2-arm/lib/libQtCore.so.4.6.2: _ZN10QByteArray6resizeEi+0x116
    #08 sp: 0x7e9046e8 ip: 0x72a95a75  /usr/local/Trolltech/QtEmbedded-4.6.2-arm/lib/libQtCore.so.4.6.2: _ZN9QIODevice7readAllEv+0x100
    #09 sp: 0x7e904710 ip: 0x76065b09  /usr/local/Kobo/libnickel.so.1.0.0: _ZN19KepubBookReaderBase13updateHtmlCssEv+0x378
    #10 sp: 0x7e904780 ip: 0x76060339  /usr/local/Kobo/libnickel.so.1.0.0: _ZN19KepubBookReaderBase9setupUserEv+0x2c4
    #11 sp: 0x7e9047d0 ip: 0x7605d5fd  /usr/local/Kobo/libnickel.so.1.0.0: _ZN19KepubBookReaderBase16startChapterLoadERK10Shortcover+0x110
    #12 sp: 0x7e904808 ip: 0x760621ab  /usr/local/Kobo/libnickel.so.1.0.0: _ZN19KepubBookReaderBase16renderShortcoverERK10Shortcover21ReadingNavigationType+0xbe
    #13 sp: 0x7e904848 ip: 0x7647fd7f  /usr/local/Kobo/libnickel.so.1.0.0: _ZN15KepubBookReader16renderShortcoverERK10Shortcover21ReadingNavigationType+0x9a
    #14 sp: 0x7e9048b0 ip: 0x76060bef  /usr/local/Kobo/libnickel.so.1.0.0: _ZN19KepubBookReaderBase29renderVolumeWithLocalBookmarkERK6Volume21ReadingNavigationType+0x1d6
    #15 sp: 0x7e904980 ip: 0x76060e19  /usr/local/Kobo/libnickel.so.1.0.0: _ZN19KepubBookReaderBase12renderVolumeERK6Volume+0x114
    #16 sp: 0x7e9049b0 ip: 0x76066203  /usr/local/Kobo/libnickel.so.1.0.0: _ZN19KepubBookReaderBase13updateHtmlCssEv+0xa72
    #22 sp: 0x7e904bf8 ip: 0x7604f1e9  /usr/local/Kobo/libnickel.so.1.0.0: _ZN24AbstractReadingViewMixin10showReaderERK6VolumeRK7QVectorI10ContentKeyEP25AbstractLibraryControllerIS0_ERK8Bookmark+0x11c
    #23 sp: 0x7e904c38 ip: 0x7604f2e1  /usr/local/Kobo/libnickel.so.1.0.0: _ZN24AbstractReadingViewMixin10showReaderERK6VolumeP25AbstractLibraryControllerIS0_ERK8Bookmark+0x20
    #24 sp: 0x7e904c60 ip: 0x764a328d  /usr/local/Kobo/libnickel.so.1.0.0: _ZN16ReadingViewMixin16showReaderOrInfoERK6VolumeP25AbstractLibraryControllerIS0_ERK8Bookmark+0xec
```

The Qt4 frames (`QtEmbedded-4.6.2-arm`, `qBadAlloc`, `QIODevice::readAll`) prove
the crash is in **native nickel**, not Kobalt. Kobalt threads were idle.

6. **Reboot** — 31 s later, boot4 starts 19:46:09.

## Necessary conditions (all must coincide)

1. A USB event drops the `showReader` hook (storage re-mount / Kobalt re-init).
2. A tap lands inside the re-init window, before the hook is re-patched.
3. The tap opens a large book in nickel's UI.
4. Nickel's `readAll` of that book exhausts memory → `bad_alloc` → SIGABRT.

Remove any one condition and there is no crash. In particular, the 203 MB book is
only the victim: opened through Kobalt it is fine (tested repeatedly).

## Why it happened only once

The book had been opened many times before without incident — always through
Kobalt, with interception active, so nickel never saw the tap. This run was the
first where a USB reconnect immediately preceded opening the big book, and the
tap fell exactly into the re-init gap (19:45:26, the same second as
`startup-opener`). It is a rare timing conjunction, not a new book problem.

Note: the other reboot in the same session (boot2 end, 19:43:08) was a **planned**
A3 reboot via NickelMenu, not a crash — see the verdict. This USB/OOM crash is
the only unplanned reboot.

## Workaround (in place)

- After USB connect/eject, wait **10–15 s** before the first tap.
- Open books **only through Kobalt**, never from nickel's library.
- This fully avoids the crash: every Kobalt-path open in the session was nominal.

## Proposed fix directions (not implemented)

1. **Hold interception across USB.** Keep the `showReader` hook patched through
   the storage re-mount instead of tearing it down and re-patching. Requires
   investigating why the hook is invalidated on USB (libnickel reload? activity
   recreation?) and whether it can survive.
2. **Arm interception first in re-init.** If the hook cannot survive USB, patch
   it at the very start of re-init (before assets hashing etc.) to minimise the
   window.
3. **`interception-ready` marker.** Emit an explicit log event when interception
   is (re)armed, so diagnostics can measure the gap and verify a post-USB tap
   landed after it. (Added as a diagnostic in patch 063; the interception fix
   itself is deferred.)
4. **What will not be done:** nickel's `readAll` cannot be changed (native,
   out of scope); taps inside nickel's own UI cannot be blocked by Kobalt.

## Open questions for the future fix

- Exact trigger that unpatches/invalidates the hook on USB (needs code reading
  of the NickelHook lifecycle + USB handling).
- Whether the hook can be kept alive across the storage re-mount, or only
  re-armed faster.
- Gap duration distribution (needs the `interception-ready` marker + device runs).

## References

- `doc/reports/beta11-run118-device-verdict.md` — full session verdict.
- `external/reports/e1846aa/stack_00.log` — crash stack (1066 lines).
- `external/reports/e1846aa/dump.zip` — diagnostics dump (ev.jsonl etc.).
- Book: "Техногенные катастрофы I", FB2, 203 MB, fingerprint `8eb41817`.

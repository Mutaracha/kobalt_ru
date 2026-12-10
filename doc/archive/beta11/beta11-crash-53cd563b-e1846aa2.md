# Анализ крашей: коммиты 53cd563b (4 Dec) и e1846aa2 (7 Dec)

## Источники

- `build/diag-53cd563b/crash-20261204-184931-215.log` — краш-лог от пользователя (4 Dec).
- `build/diag-53cd563b/diagnostics.zip` — из коммита `76f9b73` на родительской ветке
  (`external/reports/4c9d7f8/diagnostics.zip`); содержит `crash-reporting/crash-20261207-194538-215.log`
  и `diagnostics/events.jsonl` + `session.json` + `state.json`.

## Краш 1: 4 Dec 2026, 18:49:31 — SIGSEGV в libkobrowse.so (commit 53cd563b)

```
version: v1.0-beta.11
commit: 53cd563b48a11aa4d43e90ba0844a20e1868a026
signal: SIGSEGV (11)
pc 0x71a677b8 /lib/libz.so.1.2.4+0x27b8
```

Стек вызовов (активная цепочка):

```
deflate                              /lib/libz.so.1+0x3de4
createZipArchive(...)                libkobrowse.so+0x6df4a
KobrowseWindow::zipSelectedWork()    libkobrowse.so+0x5d676
KobrowseWindow::ctor lambda          libkobrowse.so+0x632c8
QFunctorSlotObject::impl             libkobrowse.so+0x63418
QMetaObject::activate                libQt5Core.so.5
QTimer::timerEvent                   libQt5Core.so.5
```

### Вывод

Краш в **Kobo-браузере** (`libkobrowse.so`), в функции `KobrowseWindow::zipSelectedWork` —
архивация выбранных книг в ZIP через zlib `deflate`. Адреса `kobalt.so+0xbb846c` и
`+0xb14f2b` в нижней части стека — это данные кучи, прочитанные как адреса возврата
(смещения далеко за пределами секции кода `kobalt.so` `0x6d35c000–0x6df41000`).

**Kobalt-читалка (`kobalt.so`) не участвует в активном стеке.** Это дефект прошивки Kobo
(браузер/ZIP/zlib 1.2.4), а не движок Kobalt. Также присутствует `TasteProfileController::
searchTextChanged` в нижней части — это поиск по вкусам Kobo, не поиск по тексту книги.

Пиковый RSS: 128 MiB (`peak_rss_kib: 128412`), `memory_pressure: false` — памяти достаточно,
краш не связан с нехваткой памяти.

### Рекомендация

Дефект вне зоны патч-серии Kobalt. Обход: не использовать функцию ZIP-архивации в Kobo-браузере
для больших наборов книг. Отдельной правки не требуется.

## Краш 2: 7 Dec 2026, 19:45:38 — SIGABRT/bad_alloc (commit e1846aa2)

```
version: v1.0-beta.11
commit: e1846aa2bec9aea73ba4fbe8c8407b3427343c20
signal: SIGABRT (6)
peak_rss_kib: 240264
```

Стек:

```
kobalt.so+0x55741a
kobalt.so+0x558156
bad_alloc                           libstdc++.so.6+0x4f22c
QByteArray::resize                  libQt5Core.so.5+0x76b36
QIODevice::readAll                  libQt5Core.so.5+0x157a74
AbstractReadingViewMixin::showReader libnickel.so.1+0xb471e8
ReadingViewMixin::showReaderOrInfo  libnickel.so.1+0xf9b28c
```

### Вывод

**Тот же класс краша, что и B3/A4 из run118** (см. `doc/reports/beta11-run118-device-verdict.md`
и `doc/reports/beta11-usb-interception-gap.md`): nickel вызывает `QIODevice::readAll` для
большого FB2 (203 MB Техногенные) в `showReader`, `QByteArray::resize` бросает `bad_alloc`,
Kobalt перехватывает через `__cxa_throw` и вызывает `abort`. Пиковый RSS 240 MiB.

Это известный дефект перехвата USB (nickel читает 203 MB в память до завершения инициализации
Kobalt). Не относится к патчу 063/064. Обход: ждать 10–15 секунд после отключения USB и
открывать книги только через Kobalt.

## Связь с патчем 064

Ни один из крашей не связан с UX-фиксом поиска (патч 064). Краш 1 — в Kobo-браузере; краш 2 —
известный OOM при открытии 203 MB файла через nickel. Патч 064 меняет только поведение
`searchText` в pre-full Hybrid-режиме.

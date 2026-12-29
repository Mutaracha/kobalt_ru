# FB2 RC1 spike §7

> **STATUS: DIAGNOSTIC NATIVE PROBE COMPLETED IN CI; §7 ACCEPTANCE IS NOT COMPLETE.**
> Это не разрешение на production FB2 и не доказательство приёмки. Production
> FB2 code не начинался, признак `fb2-split` не включён, слои `050`–`080` не
> менялись.

**Дата проверки окружения:** 28.12.2026

**RC1 base:** `8fe1ec9f22a6c43fc76c897f30f24f827e156d05`

**Export:** prepared layers `010`, `020`, `030`; FB2 layers `050`–`080` remain
`planned`.

**Diagnostic patch:** `platforms/rc1/spike/fb2-native-probe.patch`.

**Diagnostic CI:** [run `52512063588`](https://github.com/Mutaracha/kobalt_ru/actions/runs/52512063588),
source commit `318afac4`; target `kobalt-fb2-spike-tests`, CTest
`^engine[.]fb2-spike$`.

**Требование:** [план внедрения FB2, §7](fb2-implementation-inventory.md#7-обязательный-спайк).

## Что фактически проверено

В sandbox по-прежнему нет локального CMake/Ninja/Qt/Docker. Native build and
run были выполнены в отдельном CI job в container image с `QT_QPA_PLATFORM=offscreen`.
Probe использует `LVCreateMemoryStream` и прямой вызов
`LVDocView::LoadDocument(..., doc_format_fb2)`. Он не использует EPUB-only
`EngineDocument::open` для raw FB2. Это diagnostic-only patch, применяемый после
prepared RC1 `010/020/030`.

CI job completed successfully. The following are observations from that run,
not production acceptance results:

| Area | Observed result |
|---|---|
| EPUB reference | `EngineDocument::openResources` opened the EPUB fixture; `/body` and `/body/DocFragment[1]` were present. |
| Raw FB2 load | `LVDocView::LoadDocument` returned true; native DOM existed; numeric `format` was `1`; page count was `1`. |
| Raw FB2 DOM | `/FictionBook`, `/FictionBook/body[1]/section[1]`, `/FictionBook/body[2]/section[1]`, and source id `note-one` were present. |
| Raw FB2 fragments | `/body/DocFragment[1]` was absent in the raw FB2 DOM, unlike the EPUB reference observation. |
| TOC | `First chapter -> /FictionBook[1]/body[1]/section[1]`; a second entry had an empty name and path `/FictionBook[1]/body[2]`. |
| Note text | The notes section text observation was `1FB2 note text.` (the title and paragraph were concatenated by the probe's text extraction). |
| Binary | A base64 stream was created; decoded size was `70` bytes; the prefix read returned status code `0` and reported `8` bytes read. |
| Note link | `goLink("#note-one")` returned `true`, but bookmark, page-middle position, and page remained at the chapter values; note page was `0`. |
| Back navigation | `goBack()` returned `false`; bookmark and page-middle position remained unchanged. |
| Reopen/rotation observation | A second `LVDocView` loaded the same bytes and a manually restored bookmark remained on the chapter title after resize; this was not a restart/persistence test. |
| Malformed XML | The deliberately malformed fixture returned `true` from `LoadDocument`; this is an observation, not proof of controlled error handling. |
| Duplicate IDs | The duplicate-ID fixture returned `true`; two elements with id `chapter-one` were counted. |
| Flat FB2 | A flat fixture returned `true` from `LoadDocument`, but the observed page count was `0`. |

The exact saved navigation values were:

```text
chapter bookmark: /FictionBook[1]/body[1]/section[1]/title[1]/p[1]/text()[1].0
chapter middle:   /FictionBook[1]/body[1]/section[1]/p[2].0
note bookmark:    /FictionBook[1]/body[1]/section[1]/title[1]/p[1]/text()[1].0
note middle:      /FictionBook[1]/body[1]/section[1]/p[2].0
note page:        0
back result:      false
returned bookmark: /FictionBook[1]/body[1]/section[1]/title[1]/p[1]/text()[1].0
returned middle:  /FictionBook[1]/body[1]/section[1]/p[2].0
```

In particular, a true `goLink` result is only a link-resolution result here. It
does not establish that the note page was displayed. Likewise, the false
`goBack` result is recorded without inferring a production defect or claiming
that back navigation works. The complete emitted log is retained as CI artifact
`rc1-fb2-spike-log-318afac4d4d0322f5ebd8b07e62976c64d47cc0c`; the observation summary was also saved locally
at `build/fb2-spike-ci/observations.txt` (ignored diagnostic output).

### Static inventory that remains valid

- В RC1 export есть upstream `LVXMLParser` для raw FB2 в
  `src/engine/blaze/crengine/src/lvdocview.cpp` и upstream EPUB
  `DocFragment`-writer в `epubfmt.cpp`. Это подтверждает наличие базовых
  engine primitives, но не подтверждает контейнерную FB2 модель форка.
- В `src/publication` и `src/engine/blaze/adapter` нет FB2 provider/container
  integration files; в их CMake source lists FB2 references отсутствуют.
  `tests/areas.cmake` содержит FB2 test labels, но это не реализацию
  provider/container. Слои `050`–`080` ещё `planned`.
- `src/engine/blaze/adapter/document_cache.h` содержит существующие
  whole-document/cache policies для EPUB и Markdown. Per-chapter FB2 cache,
  stable `chNNN.fb2#…` positions и lazy binary container ещё не реализованы.
- Reference `rupor-github/fb2cng` inspected at commit
  `ad9a86556af9c9651a75f8c22e03baecf4276db8`: `ParseBookXML` строит полный
  типизированный DOM, `parseBinary` декодирует base64 с лимитом. Это
  reference для структуры разбора, не результат RC1 и не копируемый runtime
  компонент (GPL-3.0).

## Почему это не завершает обязательный spike

Пройденный CI probe доказывает только компиляцию, запуск direct-memory-stream
raw-FB2 path и те наблюдения, которые выше записаны. Он не доказывает:

- сравнение chapter wrapper с XHTML/`DocFragment` по блокам, стилям и языку;
- успешную навигацию в примечания и возврат назад;
- ленивое чтение `<binary>` без роста whole-book cache;
- сохранение `chNNN.fb2#…` после фактического перезапуска и поворота;
- поиск и примечания по всем главам, синтетическим кускам и cancellation;
- cold/warm chapter opening, cache isolation и interrupted write;
- controlled handling of source changes, revoked access, malformed XML,
  duplicate IDs and limit excess.

Следовательно все семь обязательных проверок ниже остаются `NOT RUN` как
приёмочный гейт. Отдельные диагностические наблюдения не заменяют эти проверки.

## Семь обязательных проверок

| № | Проверка | Статус | Необходимое доказательство |
|---|---|---|---|
| 1 | FB2 chapter wrapper против XHTML/`DocFragment`: DOM, blocks, styles, language, TOC | NOT RUN | Desktop RC1 run with before/after DOM and layout evidence |
| 2 | Link from chapter to notes and back | NOT RUN | Navigation trace and resulting positions |
| 3 | Lazy `<binary>` reads without whole-book cache growth | NOT RUN | Read ranges, cache sizes before/after |
| 4 | `chNNN.fb2#…` saved position after restart and rotation | NOT RUN | Persisted position and reopen/rotation trace |
| 5 | Search and notes across all chapters, including synthetic chunks; cancellation | NOT RUN | Search/notes results and cancellation telemetry |
| 6 | Cold/warm chapter opening, cache isolation and interrupted write | NOT RUN | Timings, cache keys/sizes and interrupted-write test |
| 7 | Source change/revocation, malformed XML, duplicate IDs and limit excess | NOT RUN | Controlled-error cases and regression results |

## Decision and next gate

No FB2 variant is approved. The old beta12 slice path remains excluded, and
production FB2 implementation must wait until all seven checks have actual
passing evidence. The native probe provides a reproducible CI diagnostic base;
the unchanged-position `goLink`/`goBack` observations and permissive malformed /
duplicate-ID / flat-FB2 results are follow-up questions for the next diagnostic
round, not grounds to claim either success or a production defect. No device
acceptance, `fb2-split` enablement, or production FB2 layer is claimed.

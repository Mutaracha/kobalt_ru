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

**Diagnostic CI:** [run `52519908296`](https://github.com/Mutaracha/kobalt_ru/actions/runs/52519908296),
job `162486424774`, source commit `857b4eb3`; target `kobalt-fb2-spike-tests`,
CTest `^engine[.]fb2-spike$`.

**Требование:** [план внедрения FB2, §7](fb2-implementation-inventory.md#7-обязательный-спайк).

## Что фактически проверено

В sandbox по-прежнему нет локального CMake/Ninja/Qt/Docker. Native build and
run были выполнены в отдельном CI job в container image с
`QT_QPA_PLATFORM=offscreen`.

Probe использует `LVCreateMemoryStream` и прямой вызов
`LVDocView::LoadDocument(..., doc_format_fb2)`. Он не использует EPUB-only
`EngineDocument::open` для raw FB2. Это diagnostic-only patch, применяемый после
prepared RC1 `010/020/030`.

Для navigation history memory-stream получает синтетическое имя `/spike.fb2`.
Это необходимо, чтобы `navigateTo` мог разобрать сохранённый путь как
`file:position`; без имени файла история получала бы путь с ведущим `:`. Fixture
содержит 48 paragraph-ов основной части, поэтому книга занимает несколько
страниц вместо одного экрана. CI job completed successfully. Ниже —
наблюдения из этого запуска, не production acceptance results.

| Area | Observed result |
|---|---|
| EPUB reference | `EngineDocument::openResources` opened the EPUB fixture; `/body` and `/body/DocFragment[1]` were present. |
| Raw FB2 load | `LVDocView::LoadDocument` returned true; native DOM existed; numeric `format` was `1`; page count was `4`; full height was `2984`. |
| Page layout | Pages were `0:0+735/f0`, `1:735+754/f0`, `2:1489+754/f0`, `3:2243+741/f0`. |
| Raw FB2 DOM | `/FictionBook`, `/FictionBook/body[1]/section[1]`, `/FictionBook/body[2]/section[1]`, and source id `note-one` were present. |
| Raw FB2 fragments | `/body/DocFragment[1]` was absent in the raw FB2 DOM, unlike the EPUB reference observation. |
| TOC | `First chapter -> /FictionBook[1]/body[1]/section[1]`; a second entry had an empty name and path `/FictionBook[1]/body[2]`. |
| Note text | The notes section text observation was `1FB2 note text.` (the title and paragraph were concatenated by the probe's text extraction). |
| Binary | A base64 stream was created; decoded size was `70` bytes; the prefix read returned status code `0` and reported `8` bytes read. |
| Page-mode note link | `goLink("#note-one")` returned `true`; page changed `0 → 3`, position changed `0 → 2243`; note target point was `0,2914` and target page was `3`. |
| Page-mode back | `goBack()` returned `true`; chapter bookmark and position `0` were restored. |
| Non-linear comparison | With `PROP_NONLINEAR_PAGEBREAK=1`, the flag was true, but page count remained `4` and `hasNonLinearFlows()` was `false`; navigation observations were the same as the default page-mode run. |
| Scroll control | `goLink` returned `true` and position changed `0 → 2184`; `goBack` returned `true` and restored position `0`. |
| Reopen/rotation observation | A second `LVDocView` loaded the same bytes and a manually restored bookmark remained on the chapter title after resize; this was not a restart/persistence test. |
| Malformed XML | The deliberately malformed fixture returned `true` from `LoadDocument`; this is an observation, not proof of controlled error handling. |
| Duplicate IDs | The duplicate-ID fixture returned `true`; two elements with id `chapter-one` were counted. |
| Flat FB2 | A flat fixture returned `true` from `LoadDocument`, but the observed page count was `0` before a separate render check. |

The exact page-mode navigation values were:

```text
chapter bookmark: /FictionBook[1]/body[1]/section[1]/title[1]/p[1]/text()[1].0
chapter position: 0
note target point: 0,2914
note target page: 3
link result: true
note page: 3
note position: 2243
note bookmark: /FictionBook[1]/body[1]/section[1]/p[38]/text()[1].44
back result: true
returned bookmark: /FictionBook[1]/body[1]/section[1]/title[1]/p[1]/text()[1].0
returned position: 0
history after link: 1/0
history after back: 0/2
scroll note position: 2184
scroll back result: true
scroll returned position: 0
nonlinear flows: false
```

The note bookmark is on `body[1]`, not on the notes `body[2]`: in page mode
`getBookmark()` derives a pointer from the start of the current page, while the
note target itself is lower on page `3`. Thus the run establishes page/position
navigation, but not an exact note bookmark or a separate notes flow. The scroll
control similarly records movement, not exact target restoration.

### Earlier small-fixture results are superseded

The first probe used a document only `229` units high in an `800`-unit viewport
and had no synthetic file name. Its one-page positions, clamped scroll position,
and `goBack() == false` were setup artifacts, not evidence of a production
navigation defect. The multi-page fixture and synthetic file identity above are
the authoritative observations for this diagnostic round.

The complete emitted log is retained as CI artifact
`rc1-fb2-spike-log-857b4eb31990718cbce138966a57f6dcaaef8243`; the observation
summary was also saved locally at `build/fb2-spike-ci/final-observations.txt`
(ignored diagnostic output).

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

Пройденный CI probe доказывает компиляцию, запуск direct-memory-stream raw-FB2
path и перечисленные наблюдения. Он не доказывает:

- сравнение chapter wrapper с XHTML/`DocFragment` по блокам, стилям и языку;
- точную навигацию к note bookmark и корректный отдельный notes flow;
- ленивое чтение `<binary>` без роста whole-book cache;
- сохранение `chNNN.fb2#…` после фактического перезапуска и поворота;
- поиск и примечания по всем главам, синтетическим кускам и cancellation;
- cold/warm chapter opening, cache isolation and interrupted write;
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
the remaining questions are the exact note bookmark, the absent non-linear
flow, and permissive malformed / duplicate-ID / flat-FB2 behavior. No device
acceptance, `fb2-split` enablement, or production FB2 layer is claimed.

# FB2 RC1 spike §7

> **STATUS: DIAGNOSTIC WRAPPER/NAVIGATION PROBE COMPLETED IN CI; §7 GATE NOT PASSED (2 PASS / 0 FAIL / 5 BLOCKED).**
> Это не разрешение на production FB2 и не доказательство приёмки. Production
> FB2 code не начинался, признак `fb2-split` не включён, слои `050`–`080` не
> менялись.

**Дата проверки окружения:** 28.12.2026

**RC1 base:** `8fe1ec9f22a6c43fc76c897f30f24f827e156d05`

**Export:** prepared layers `010`, `020`, `030`; FB2 layers `050`–`080` remain
`planned`.

**Diagnostic patches:** `platforms/rc1/spike/fb2-native-probe.patch` and
`platforms/rc1/spike/fb2-chapter-probe.patch`. The separate
`fb2-markup-prototype.patch` remains an FB2-to-EPUB/Markup prototype, not a
raw-FB2 acceptance route.

**Diagnostic CI:** [run `52790652394`](https://github.com/Mutaracha/kobalt_ru/actions/runs/52790652394),
job `163402706622`, source commit `0b2c4844580941c67fc29d4e8decbd5b143c456a`; target
`kobalt-fb2-spike-tests` and `kobalt-fb2-markup-tests`, CTest
`^engine[.]fb2-(spike|markup)$`. The Actions job is green because the diagnostic
executables completed; the raw-FB2 acceptance gate is still `NOT_PASSED`.

**§7 result:** `SPIKE7-SUMMARY PASS=2 FAIL=0 BLOCKED=5`;
`SPIKE7-GATE NOT_PASSED`. `SPIKE8-NATIVE-GATE PASS` remains a separate
FB2-to-EPUB diagnostic prototype result, not raw-FB2 acceptance.

**Log artifact:** ID `18256828622`, name
`rc1-fb2-spike-log-0b2c4844580941c67fc29d4e8decbd5b143c456a`, size `8792` bytes.
The native export artifact is ID `18257242605`. Both are diagnostic output, not
package or device acceptance.

The diagnostic patches contain explicit corrections for FB2 stream metadata,
controlled parse refusal, and an in-memory chapter-wrapper/navigation probe in
`lvdocview.cpp` plus its native tests. They do not add a production FB2 layer,
enable `fb2-split`, or change the prepared `010`–`030` series.

**Требование:** [план внедрения FB2, §7](fb2-implementation-inventory.md#7-обязательный-спайк).

## Current wrapper/navigation diagnostic (run `52790652394`)

The new chapter probe calls `LVDocView::LoadFb2ChapterProbe` directly with a
memory stream. It builds an in-memory `DocFragment` for each top-level FB2
body, preserves the source metadata, rewrites cross-fragment note hrefs, and
builds a diagnostic TOC. It does not add a `ReaderSource` FB2 branch, a lazy
chapter container, persistent chapter cache, or production discovery. The EPUB
reference is opened through the existing EPUB path and is not converted from
FB2.

| № | Diagnostic status | Actual desktop evidence |
|---|---|---|
| 1 | **PASS (in-memory probe)** | `probeFragment=true`, reference `true`; probe/reference paragraphs `true/true`; block methods `3/3`; probe language `en`, reference `en`; styles and rendered blocks pass; TOC signatures match `First chapter->chapter-one;1->note-one`; notes fragment has `NonLinear` and `Source=ch001.fb2`. This is fixture-level wrapper parity, not lazy chapter resources. |
| 2 | **PASS (in-memory probe)** | Rewritten href `#_doc_fragment_001_ note-one`; `linked=true back=true`; page `0 → 3`, position `0 → 2243`, bookmark restored `true`, notes flow `true`. No lazy spine window is claimed. |
| 3 | **BLOCKED** | Binary decoded size `70`; ranged read `seek=8`, `status=0`, `read=8`; cache files `1 → 1`. No FB2 lazy binary container/index exists for acceptance. |
| 4 | **BLOCKED** | Raw nonzero-position control passes; persisted XPath and reopen/rotation positions are recorded. Stable `chNNN.fb2#…` persistence is not implemented. |
| 5 | **BLOCKED** | Raw chapter, notes and cross-inline-text-node DOM searches pass. All-chapter jobs, synthetic-chunk mapping and cancellation are absent. |
| 6 | **BLOCKED** | Generic cache policy and two raw whole-book opens pass (`cold=1ms`, `repeat=1ms`); these are not per-chapter cold/warm cache measurements. |
| 7 | **BLOCKED** | Malformed XML and duplicate IDs return `false` from raw `LoadDocument`; flat FB2 renders, SourceLease/fresh-byte controls pass. Source-generation/revocation integration and limit policy remain unimplemented. |

The exact current gate lines are:

```text
SPIKE7-SUMMARY PASS=2 FAIL=0 BLOCKED=5
SPIKE7-GATE NOT_PASSED
```

The two passing lines are diagnostic results only. They do not satisfy the
remaining five checks, EPUB/Markdown regression acceptance, measured
performance, Kobo Qt5 package validation, or physical-device scenarios.

## Previous raw-FB2 baseline (run `52781755135`)

The previous empty raw language was traced to the stream-loading boundary, not
to the fixture: the fixture already contained `<lang>en</lang>`. A fresh
`LVDocView` constructor creates a default document with `DOC_PROP_TITLE="No
document"`; the stream `LoadDocument` path did not clear those properties, so
the existing `title.empty()` guard skipped FB2 metadata extraction. The
diagnostic patch now extracts FB2 metadata from the parsed source whenever the
detected format is FB2, while retaining the existing guard for other formats.
The new `fresh-stream-fb2-metadata` control requires title `FB2 spike` and
language `en` and passes in CI.

For §7.7, the diagnostic parser now records malformed nesting, multiple root
elements, unclosed elements and duplicate unqualified `id` attributes only in
the FB2-only `LVXMLParser` mode. It continues the existing tolerant DOM recovery
and returns the refusal after parsing; EPUB/HTML parsing is not switched to this
mode. `LVDocView` now destroys the writer before creating the parse-error
document, avoiding the writer/dangling-document crash exposed by the first
strict probes. These are diagnostic patch changes, not a production FB2 layer.

| № | Baseline status | Actual desktop evidence |
|---|---|---|
| 1 | **BLOCKED** | `rawFragment=false`, reference `true`; raw title/language `FB2 spike/en`, reference language `en`; raw DOM/TOC and language controls pass. The chapter wrapper/`DocFragment` bridge is still absent. |
| 2 | **BLOCKED** | Raw whole-book link/back control passes (`loaded=true linked=true back=true`, page `0 → 3`, bookmark restored); chapter window and separate notes flow are absent. |
| 3 | **BLOCKED** | Binary decoded size `70`; ranged read `seek=8`, `status=0`, `read=8`; cache files `1 → 1`. No FB2 lazy binary container/index exists for acceptance. |
| 4 | **BLOCKED** | Raw nonzero-position control passes; persisted XPath and reopen/rotation positions are recorded. Stable `chNNN.fb2#…` persistence is not implemented. |
| 5 | **BLOCKED** | Raw chapter, notes and cross-inline-text-node DOM searches pass. All-chapter jobs, synthetic-chunk mapping and cancellation are absent. |
| 6 | **BLOCKED** | Generic cache policy and two raw whole-book opens pass (`cold=1ms`, `repeat=1ms`); these are not per-chapter cold/warm cache measurements. |
| 7 | **BLOCKED** | Malformed XML and duplicate IDs now return `false` from raw `LoadDocument`; flat FB2 renders, SourceLease/fresh-byte controls pass. Source-generation/revocation integration and limit policy remain unimplemented, so the complete §7.7 check is not passed. |

The baseline exact gate lines were:

```text
SPIKE7-SUMMARY PASS=0 FAIL=0 BLOCKED=7
SPIKE7-GATE NOT_PASSED
```

## Earlier raw-FB2 observations (run `52519908296`)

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
страниц вместо одного экрана. The earlier CI job completed successfully as a
diagnostic executable. Ниже сначала приведены более ранние наблюдения raw-FB2
(run `52519908296`), а затем — итоговые результаты семи проверок из run
`52543586656`. Ни одно из них не является production acceptance results.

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

The earlier complete emitted log is retained as CI artifact
`rc1-fb2-spike-log-857b4eb31990718cbce138966a57f6dcaaef8243`; its observation
summary was saved locally at `build/fb2-spike-ci/final-observations.txt`.
The final run's artifact and annotation extract are listed at the top of this
report (both are diagnostic output, not acceptance evidence by themselves).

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

## Earlier §7 desktop gate results (run `52543586656`; superseded by `52781755135`)

Эти статусы получены из native desktop CI, а не из static inspection. `PASS`
ниже означал бы прохождение всей соответствующей проверки; raw control `PASS`
только подтверждает отдельный engine primitive.

| № | Status | Actual desktop evidence |
|---|---|---|
| 1 | **FAIL** | Raw FB2 `/body/DocFragment[1]` absent; EPUB reference present. Raw language is empty while the reference is `en`; raw DOM/TOC control passed. Raw language/style/TOC observations were `/true/2` versus `en/false/1`; differing fixtures/wrappers make the style/TOC numbers observations, not parity proof. |
| 2 | **BLOCKED** | Raw whole-book control passed: `loaded=true`, `linked=true`, `back=true`, page `0 → 3`, `bookmarkRestored=true`. The chapter wrapper and separate notes flow are absent, so chapter-to-notes acceptance is not established. |
| 3 | **BLOCKED** | Binary decoded size `70`; ranged read `seek=8`, `status=0`, `read=8`. Cache was enabled and file count stayed `1 → 1`; there is no FB2 binary index/lazy chapter container to prove the required behavior. |
| 4 | **BLOCKED** | Raw nonzero-position control passed: selected internal page `2`, position `1489`; persisted XPath `/FictionBook[1]/body[1]/section[1]/p[25]/text()[1].44`; restored position `1489`, rotated position `1083`. Stable `chNNN.fb2#…` mapping and restart integration are absent. |
| 5 | **BLOCKED** | Raw DOM search passed for chapter (`true/1`), notes (`true/1`), and cross-inline-text-node search (`true/1`). All-chapter search jobs, synthetic-chunk mapping, and cancellation are not implemented. |
| 6 | **BLOCKED** | Generic disabled-cache/key-isolation policy and two raw whole-book opens passed; observed raw timings were `cold=1ms`, `repeat=1ms`. These are not cold/warm chapter-cache measurements; per-chapter isolation and interrupted write remain untested. |
| 7 | **FAIL** | Malformed XML returned `true`; duplicate IDs returned `true` with `ids=2`. Flat FB2 loaded and rendered (`pages=1`), and SourceLease/fresh-byte controls passed. Source generation/revocation integration and limit policy remain untested. |

The exact gate lines are:

```text
SPIKE7-SUMMARY PASS=0 FAIL=2 BLOCKED=5
SPIKE7-GATE NOT_PASSED
```

The complete annotation extract, including the raw control values, is in
`build/fb2-spike-ci/audit-observations.txt` (ignored diagnostic output). The CI
artifact named at the top contains the complete native log.

## Почему это не завершает обязательный spike

Пройденный CI probe доказывает компиляцию, запуск direct-memory-stream raw-FB2
path и два ограниченных in-memory diagnostic checks: chapter wrapper/`DocFragment`
паритет на fixture и переход по note link с возвратом. Это не production
chapter/container integration и не полная приёмка §7.

Остаются `BLOCKED` следующие свойства:

- ленивое чтение `<binary>` без роста whole-book cache;
- сохранение `chNNN.fb2#…` после фактического перезапуска и поворота;
- поиск и примечания по всем главам, синтетическим кускам и cancellation;
- cold/warm chapter opening, cache isolation and interrupted write;
- controlled handling of source changes, revoked access, malformed XML,
  duplicate IDs and limit excess.

Следовательно общий гейт остаётся `NOT_PASSED`: две диагностические проверки
имеют `PASS`, но пять обязательных проверок остаются `BLOCKED`. Passing raw
controls для malformed XML и duplicate IDs не заменяют приёмочный гейт и не
dоказывают source-generation/revocation integration или limit policy.

## Семь обязательных проверок

| № | Проверка | Статус | Фактическое доказательство / оставшийся гейт |
|---|---|---|---|
| 1 | FB2 chapter wrapper против XHTML/`DocFragment`: DOM, blocks, styles, language, TOC | **PASS (in-memory diagnostic)** | Run `52790652394`: probe/reference fragments and paragraphs present; block methods `3/3`; styles, language `en`, matching TOC signatures `First chapter->chapter-one;1->note-one`, and notes fragment pass. Lazy chapter resources are not included. |
| 2 | Link from chapter to notes and back | **PASS (in-memory diagnostic)** | Run `52790652394`: rewritten note href, `linked=true back=true`, page `0 → 3`, position `0 → 2243`, bookmark restored; no lazy spine window is claimed. |
| 3 | Lazy `<binary>` reads without whole-book cache growth | **BLOCKED** | Offset read passed (`seek=8`, `read=8`); cache files `1 → 1`, but no FB2 lazy binary container/index exists for acceptance. |
| 4 | `chNNN.fb2#…` saved position after restart and rotation | **BLOCKED** | Raw XPath position `1489` survived reopen and rotation (`1489 → 1083`); stable `chNNN.fb2#…` persistence is not implemented. |
| 5 | Search and notes across all chapters, including synthetic chunks; cancellation | **BLOCKED** | Raw chapter/notes/cross-node searches passed; all-chapter jobs, synthetic mapping and cancellation are absent. |
| 6 | Cold/warm chapter opening, cache isolation and interrupted write | **BLOCKED** | Generic policy and raw open controls passed; no per-chapter cold/warm cache, isolation, or interrupted-write evidence. |
| 7 | Source change/revocation, malformed XML, duplicate IDs and limit excess | **BLOCKED** | Run `52790652394`: malformed XML and duplicate IDs are refused (`LoadDocument=false`), and flat FB2 renders; source-generation/revocation integration and limit policy remain unimplemented. |

## Decision and next gate

No FB2 variant is approved. The old beta12 slice path remains excluded, and
production FB2 implementation must wait until all seven checks have actual
passing evidence. The native probe provides a reproducible CI diagnostic base;
the current blockers are lazy chapter/container integration, stable positions,
all-chapter search/cache behavior, and unfinished source-generation/revocation
and limit-policy integration. The stream metadata defect, diagnostic
malformed/duplicate-ID refusal, and in-memory wrapper/navigation probe are fixed
only in diagnostic patches with passing native controls; they are not production
FB2 layers. No raw-FB2 device acceptance, `fb2-split` enablement, or production
FB2 layer is claimed.

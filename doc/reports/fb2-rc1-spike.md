# FB2 RC1 spike §7

> **STATUS: NOT RUN / BLOCKED.** Это не выполненный spike и не доказательство
> приёмки. Production FB2 code не начинался, признак `fb2-split` не включён.

**Дата проверки окружения:** 28.12.2026  
**RC1 base:** `8fe1ec9f22a6c43fc76c897f30f24f827e156d05`  
**Export:** `build/source-rc1`, policy `rc1-partial-series`, prepared layers
`010`, `020`, `030`; FB2 layers `050`–`080` остаются `planned`.  
**Требование:** [план внедрения FB2, §7](fb2-implementation-inventory.md#7-обязательный-спайк).

## Что фактически проверено

Это статический inspection, а не desktop runtime spike.

- В RC1 export есть upstream `LVXMLParser` для raw FB2 в
  `src/engine/blaze/crengine/src/lvdocview.cpp` и upstream EPUB
  `DocFragment`-writer в `epubfmt.cpp`. Это подтверждает наличие базовых
  engine primitives, но не подтверждает контейнерную FB2 модель форка.
- В `src/publication` и `src/engine/blaze/adapter` нет FB2 provider/container
  integration files; в их CMake source lists FB2 references отсутствуют.
  `tests/areas.cmake` содержит FB2 test labels, но это не реализацию
  provider/container.
  Слои `050`–`080`, в которых должна появиться эта интеграция, ещё `planned`.
- `src/engine/blaze/adapter/document_cache.h` содержит существующие
  whole-document/cache policies для EPUB и Markdown. Per-chapter FB2 cache,
  stable `chNNN.fb2#…` positions и lazy binary container ещё не реализованы.
- Reference `rupor-github/fb2cng` inspected at commit
  `ad9a86556af9c9651a75f8c22e03baecf4276db8`: `ParseBookXML` строит полный
  типизированный DOM, `parseBinary` декодирует base64 с лимитом. Это
  reference для структуры разбора, не результат RC1 и не копируемый runtime
  компонент (GPL-3.0).

## Почему runtime spike не выполнен

В песочнице отсутствуют `cmake`, `ninja`, `qmake`, `qmake6`, Docker и Podman.
Доступен только `g++` и Python; Qt SDK и prepared native/container SDK не
установлены. RC1 desktop build requires CMake 3.22+, Ninja and a compatible
Qt SDK; поэтому нельзя собрать или запустить desktop RC1 binary.

Попытка получить pinned `kobuild-Linux-x86_64.tar` из GitHub release
`v1.0.0-rc` завершилась ошибкой после redirect на
`objects.githubusercontent.com` (`SSL_ERROR_SYSCALL`); этот host не входит в
разрешённые sandbox outbound hosts. Повторять download не имеет смысла без
другого разрешённого источника SDK или готового environment.

Следовательно нет никаких runtime measurements, DOM/page screenshots, cache
sizes, link/position results или failure observations для §7.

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
passing evidence. To complete this report, provide a native RC1 desktop SDK
(or an equivalent prepared CI environment), then run the same checks on the
pinned RC1 export and replace each `NOT RUN` with command, source commit,
observed result and unrun-check notes. A documentation-only report or a
static inspection is not a substitute for this gate.
